"""
Tutorial 04: Natural Language Product Filters (Hierarchical RAG)
================================================================
Convert natural language queries to Weaviate filters.

Run: python implementation.py
"""

import os
import json
import dspy
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from weaviate.classes.query import Filter
from pydantic import BaseModel, Field
from typing import Literal, Optional, Any
from dotenv import load_dotenv

load_dotenv()

# =============================================================================
# WEAVIATE CONNECTION
# =============================================================================

def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )

_client = None

# =============================================================================
# COLLECTION SETUP (same as previous tutorials)
# =============================================================================

def setup_collection(client):
    if client.collections.exists("Products"):
        return

    client.collections.create(
        name="Products",
        vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
        properties=[
            Property(name="product_id", data_type=DataType.TEXT),
            Property(name="name", data_type=DataType.TEXT),
            Property(name="description", data_type=DataType.TEXT),
            Property(name="price", data_type=DataType.NUMBER),
            Property(name="category", data_type=DataType.TEXT),
            Property(name="subcategory", data_type=DataType.TEXT),
            Property(name="brand", data_type=DataType.TEXT),
            Property(name="rating", data_type=DataType.NUMBER),
            Property(name="review_count", data_type=DataType.INT),
            Property(name="in_stock", data_type=DataType.BOOL),
        ]
    )

def load_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    products = client.collections.get("Products")
    if products.aggregate.over_all(total_count=True).total_count > 0:
        return

    with products.batch.dynamic() as batch:
        for product in data["products"]:
            product_data = {k: v for k, v in product.items() if k != "features"}
            batch.add_object(properties=product_data)

# =============================================================================
# FILTER MODELS
# =============================================================================

class SearchFilter(BaseModel):
    """A single filter condition."""
    field: str = Field(description="Property name to filter on")
    operator: Literal["equal", "not_equal", "greater_than", "less_than", "greater_or_equal", "less_or_equal", "contains"] = Field(
        description="Comparison operator"
    )
    value: Any = Field(description="Value to compare against")


class ParsedQuery(BaseModel):
    """Fully parsed search query."""
    search_text: str = Field(description="Text for semantic search")
    filters: list[SearchFilter] = Field(default_factory=list)
    sort_by: Optional[str] = Field(default=None, description="Field to sort by")
    sort_order: Literal["asc", "desc"] = Field(default="desc")

# =============================================================================
# FILTER CONVERSION
# =============================================================================

def convert_filter_to_weaviate(f: SearchFilter) -> Filter:
    """Convert a SearchFilter to Weaviate Filter object."""
    prop = Filter.by_property(f.field)

    if f.operator == "equal":
        return prop.equal(f.value)
    elif f.operator == "not_equal":
        return prop.not_equal(f.value)
    elif f.operator == "greater_than":
        return prop.greater_than(f.value)
    elif f.operator == "less_than":
        return prop.less_than(f.value)
    elif f.operator == "greater_or_equal":
        return prop.greater_or_equal(f.value)
    elif f.operator == "less_or_equal":
        return prop.less_or_equal(f.value)
    elif f.operator == "contains":
        if isinstance(f.value, list):
            return prop.contains_any(f.value)
        return prop.contains_any([f.value])
    else:
        raise ValueError(f"Unknown operator: {f.operator}")


def build_weaviate_filter(filters: list[SearchFilter]) -> Optional[Filter]:
    """Build combined Weaviate filter from list of SearchFilters."""
    if not filters:
        return None

    weaviate_filters = []
    for f in filters:
        try:
            weaviate_filters.append(convert_filter_to_weaviate(f))
        except Exception as e:
            print(f"  ⚠️ Skipping invalid filter: {e}")

    if not weaviate_filters:
        return None

    if len(weaviate_filters) == 1:
        return weaviate_filters[0]

    return Filter.all_of(weaviate_filters)

# =============================================================================
# QUERY CONSTRUCTION
# =============================================================================

class QueryConstruction(dspy.Signature):
    """Parse a natural language product search into structured components.

    Extract:
    - search_text: The core semantic search (what the user is looking for)
    - filters: Specific constraints (price, rating, category, brand, in_stock)

    Available filter fields:
    - price (number): Price in USD
    - rating (number): 0-5 scale
    - category (text): Electronics, Home & Kitchen, Sports & Outdoors, Office, Beauty, Baby
    - brand (text): Product brand name
    - in_stock (boolean): true/false
    """

    user_query: str = dspy.InputField(desc="Natural language search query")

    search_text: str = dspy.OutputField(desc="Core search terms for semantic matching")
    filters_json: str = dspy.OutputField(
        desc='JSON array of filters. Each filter: {"field": "...", "operator": "equal|greater_than|less_than|greater_or_equal|less_or_equal", "value": ...}'
    )
    reasoning: str = dspy.OutputField(desc="Brief explanation of how you parsed the query")

# =============================================================================
# HIERARCHICAL RAG AGENT
# =============================================================================

class HierarchicalRAGAgent:
    """Agent that converts natural language to filtered Weaviate queries."""

    def __init__(self, model: str = "claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")

    def parse_query(self, query: str) -> ParsedQuery:
        """Use LLM to parse natural language into structured query."""

        constructor = dspy.ChainOfThought(QueryConstruction)
        result = constructor(user_query=query, lm=self.model)

        print(f"  🧠 Reasoning: {result.reasoning}")
        print(f"  🔍 Search text: {result.search_text}")
        print(f"  🔧 Filters: {result.filters_json}")

        # Parse filters JSON
        try:
            filters_data = json.loads(result.filters_json)
            if not isinstance(filters_data, list):
                filters_data = [filters_data] if filters_data else []
            filters = [SearchFilter(**f) for f in filters_data]
        except Exception as e:
            print(f"  ⚠️ Filter parsing failed: {e}")
            filters = []

        return ParsedQuery(
            search_text=result.search_text,
            filters=filters
        )

    def search(self, query: str, limit: int = 5) -> list[dict]:
        """Execute a natural language search with automatic filter extraction."""

        print(f"\n📝 Parsing query: '{query}'")

        # 1. Parse query into structured form
        parsed = self.parse_query(query)

        # 2. Build Weaviate filter
        weaviate_filter = build_weaviate_filter(parsed.filters)

        if weaviate_filter:
            print(f"  ✅ Filters applied: {len(parsed.filters)}")
        else:
            print(f"  ℹ️ No filters extracted (using pure semantic search)")

        # 3. Execute search
        products = _client.collections.get("Products")

        response = products.query.hybrid(
            query=parsed.search_text,
            filters=weaviate_filter,
            limit=limit,
            alpha=0.5
        )

        return [obj.properties for obj in response.objects]

    def search_with_explanation(self, query: str, limit: int = 5) -> dict:
        """Search and return both results and query interpretation."""

        parsed = self.parse_query(query)
        weaviate_filter = build_weaviate_filter(parsed.filters)

        products = _client.collections.get("Products")
        response = products.query.hybrid(
            query=parsed.search_text,
            filters=weaviate_filter,
            limit=limit
        )

        return {
            "original_query": query,
            "interpreted_as": {
                "search_text": parsed.search_text,
                "filters": [f.model_dump() for f in parsed.filters]
            },
            "results": [obj.properties for obj in response.objects],
            "result_count": len(response.objects)
        }

# =============================================================================
# MAIN
# =============================================================================

def main():
    global _client

    print("=" * 60)
    print("Tutorial 04: Natural Language Product Filters")
    print("=" * 60)

    # Connect
    print("\n1. Connecting to Weaviate...")
    _client = get_client()

    # Setup
    print("2. Setting up data...")
    setup_collection(_client)
    load_data(_client)

    # Create agent
    print("3. Creating Hierarchical RAG Agent...")
    agent = HierarchicalRAGAgent()

    # Test queries with varying complexity
    print("\n4. Testing natural language queries...\n")
    print("=" * 60)

    test_queries = [
        # Simple semantic
        "wireless headphones",

        # Price constraint
        "headphones under $300",

        # Rating constraint
        "highly rated products with 4.5 stars or above",

        # Category + price
        "kitchen appliances under $200",

        # Multiple constraints
        "office equipment between $50 and $150 that's in stock",

        # Brand specific
        "products from ProSound brand",

        # Complex natural language
        "I need something for my home office, good quality but not too expensive",
    ]

    for query in test_queries:
        print(f"\n🛒 Query: {query}")
        print("-" * 50)

        results = agent.search(query, limit=3)

        print(f"\n📦 Results ({len(results)} found):")
        for r in results:
            stock = "✓" if r.get('in_stock') else "✗"
            print(f"  {stock} {r['name']}")
            print(f"     ${r['price']:.2f} | {r['rating']}/5 | {r['brand']}")

        print("=" * 60)

    # Interactive mode
    print("\n5. Interactive mode (type 'quit' to exit)")

    while True:
        try:
            query = input("\n🛒 Your search: ").strip()
            if query.lower() in ['quit', 'exit', 'q']:
                break
            if not query:
                continue

            result = agent.search_with_explanation(query)

            print(f"\n🔍 Interpreted as: {result['interpreted_as']['search_text']}")
            if result['interpreted_as']['filters']:
                print("📋 Filters:")
                for f in result['interpreted_as']['filters']:
                    print(f"   - {f['field']} {f['operator']} {f['value']}")

            print(f"\n📦 Results ({result['result_count']}):")
            for r in result['results']:
                print(f"  - {r['name']}: ${r['price']:.2f} ({r['rating']}/5)")

        except KeyboardInterrupt:
            break

    _client.close()
    print("\n\nGoodbye! 👋")


if __name__ == "__main__":
    main()
