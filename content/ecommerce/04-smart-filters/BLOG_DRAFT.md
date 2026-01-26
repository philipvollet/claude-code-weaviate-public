# Natural Language to Database Filters with Hierarchical RAG

> Build an agent that converts "headphones under $200 with good reviews" into precise database queries.

**Pattern:** Hierarchical RAG | **Difficulty:** Advanced | **Time:** 60 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate Filtering](https://weaviate.io/developers/weaviate/search/filters) | Complete guide to filter operations |
| [Agentic RAG Patterns](https://weaviate.io/blog/what-is-agentic-rag) | Understanding hierarchical retrieval |
| [Hybrid Search + Filters](https://weaviate.io/developers/weaviate/search/hybrid) | Combining semantic search with filters |
| [Pydantic with LLMs](https://dspy.ai/) | Structured output parsing |

---

## What You'll Learn

- Converting natural language to structured filters
- Using Pydantic models for query construction
- Two-stage retrieval with filter extraction
- Handling complex multi-constraint queries

---

## Prerequisites

- Completed Tutorials 01-03 (understand RAG and agents)
- Python 3.10+
- Familiarity with Pydantic models
- Weaviate Cloud account

---

## The Problem

Users express constraints naturally:

- *"Headphones under $200"* → `price < 200`
- *"Highly rated kitchen appliances"* → `category = "Home & Kitchen" AND rating >= 4.5`
- *"Office equipment in stock between $50-150"* → `category = "Office" AND in_stock = true AND price >= 50 AND price <= 150`

Naive RAG retrieves by semantic similarity but **ignores these constraints**. You might get a $500 product when the user said "under $200".

**Hierarchical RAG** adds a filter extraction layer before retrieval.

---

## Architecture

```mermaid
flowchart TD
    A[Natural Language Query] --> B[Filter Extraction Agent]
    B --> C[Pydantic Filter Model]
    C --> D[Convert to Weaviate Filters]
    D --> E[Hybrid Search + Filters]
    E --> F[Filtered Results]
    F --> G[Generate Response]

    style B fill:#FFD700
    style D fill:#4169E1
```

The "hierarchy" comes from the **nested agent** that constructs filters before the main retrieval happens.

---

## Step-by-Step Implementation

### Step 1: Define Filter Models with Pydantic

```python
from pydantic import BaseModel, Field
from typing import Literal, Optional, Any

class SearchFilter(BaseModel):
    """A single filter condition."""
    field: str = Field(description="Property name to filter on")
    operator: Literal[
        "equal", "not_equal",
        "greater_than", "less_than",
        "greater_or_equal", "less_or_equal",
        "contains"
    ] = Field(description="Comparison operator")
    value: Any = Field(description="Value to compare against")


class ParsedQuery(BaseModel):
    """Fully parsed search query."""
    search_text: str = Field(description="Text for semantic search")
    filters: list[SearchFilter] = Field(default_factory=list)
    sort_by: Optional[str] = Field(default=None)
    sort_order: Literal["asc", "desc"] = Field(default="desc")
```

**Key point:** Pydantic models give you validation and clear structure for the LLM to target.

### Step 2: Create Filter Conversion Functions

```python
from weaviate.classes.query import Filter

def convert_filter_to_weaviate(f: SearchFilter) -> Filter:
    """Convert a SearchFilter to Weaviate Filter object."""
    prop = Filter.by_property(f.field)

    operators = {
        "equal": prop.equal,
        "not_equal": prop.not_equal,
        "greater_than": prop.greater_than,
        "less_than": prop.less_than,
        "greater_or_equal": prop.greater_or_equal,
        "less_or_equal": prop.less_or_equal,
    }

    if f.operator in operators:
        return operators[f.operator](f.value)
    elif f.operator == "contains":
        values = f.value if isinstance(f.value, list) else [f.value]
        return prop.contains_any(values)
    else:
        raise ValueError(f"Unknown operator: {f.operator}")


def build_weaviate_filter(filters: list[SearchFilter]) -> Optional[Filter]:
    """Combine multiple filters with AND logic."""
    if not filters:
        return None

    weaviate_filters = []
    for f in filters:
        try:
            weaviate_filters.append(convert_filter_to_weaviate(f))
        except Exception as e:
            print(f"  Skipping invalid filter: {e}")

    if len(weaviate_filters) == 1:
        return weaviate_filters[0]

    return Filter.all_of(weaviate_filters)  # AND all filters together
```

### Step 3: Define the Query Construction Signature

```python
import dspy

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
        desc='JSON array of filters. Format: [{"field": "price", "operator": "less_than", "value": 200}]'
    )
    reasoning: str = dspy.OutputField(desc="Brief explanation of parsing")
```

**Key point:** The docstring tells the LLM exactly what fields and operators are available.

### Step 4: Build the Hierarchical RAG Agent

```python
import json

class HierarchicalRAGAgent:
    """Agent that converts natural language to filtered Weaviate queries."""

    def __init__(self, model: str = "claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")

    def parse_query(self, query: str) -> ParsedQuery:
        """Use LLM to parse natural language into structured query."""

        constructor = dspy.ChainOfThought(QueryConstruction)
        result = constructor(user_query=query, lm=self.model)

        print(f"  Reasoning: {result.reasoning}")
        print(f"  Search text: {result.search_text}")
        print(f"  Filters JSON: {result.filters_json}")

        # Parse the JSON output
        try:
            filters_data = json.loads(result.filters_json)
            if not isinstance(filters_data, list):
                filters_data = [filters_data] if filters_data else []
            filters = [SearchFilter(**f) for f in filters_data]
        except Exception as e:
            print(f"  Filter parsing failed: {e}")
            filters = []

        return ParsedQuery(search_text=result.search_text, filters=filters)

    def search(self, query: str, limit: int = 5) -> list[dict]:
        """Execute a natural language search with automatic filters."""

        print(f"\nParsing: '{query}'")

        # Stage 1: Parse query into structured form
        parsed = self.parse_query(query)

        # Stage 2: Build Weaviate filter
        weaviate_filter = build_weaviate_filter(parsed.filters)

        if weaviate_filter:
            print(f"  Applied {len(parsed.filters)} filter(s)")
        else:
            print(f"  No filters (pure semantic search)")

        # Stage 3: Execute filtered hybrid search
        products = _client.collections.get("Products")

        response = products.query.hybrid(
            query=parsed.search_text,
            filters=weaviate_filter,
            limit=limit,
            alpha=0.5
        )

        return [obj.properties for obj in response.objects]
```

### Step 5: Test Complex Queries

```python
def main():
    global _client

    _client = get_client()
    setup_collection(_client)
    load_data(_client)

    agent = HierarchicalRAGAgent()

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

        # Complex natural language
        "I need something for my home office, good quality but not too expensive",
    ]

    for query in test_queries:
        print(f"\n{'='*50}")
        print(f"Query: {query}")

        results = agent.search(query, limit=3)

        print(f"\nResults ({len(results)}):")
        for r in results:
            stock = "In Stock" if r.get('in_stock') else "Out of Stock"
            print(f"  - {r['name']}: ${r['price']:.2f} | {r['rating']}/5 | {stock}")

    _client.close()
```

---

## Example Output

```
==================================================
Query: office equipment between $50 and $150 that's in stock

Parsing: 'office equipment between $50 and $150 that's in stock'
  Reasoning: User wants office items, price range $50-150, must be available
  Search text: office equipment
  Filters JSON: [
    {"field": "category", "operator": "equal", "value": "Office"},
    {"field": "price", "operator": "greater_or_equal", "value": 50},
    {"field": "price", "operator": "less_or_equal", "value": 150},
    {"field": "in_stock", "operator": "equal", "value": true}
  ]
  Applied 4 filter(s)

Results (3):
  - ErgoDesk Pro Stand: $89.99 | 4.6/5 | In Stock
  - QuietType Keyboard: $79.99 | 4.4/5 | In Stock
  - FocusLight Desk Lamp: $54.99 | 4.3/5 | In Stock
```

Notice how **all results** match the constraints - unlike naive RAG which might return out-of-budget items.

---

## Common Query Patterns

| User Says | Extracted Filter |
|-----------|-----------------|
| "under $200" | `price < 200` |
| "at least 4 stars" | `rating >= 4` |
| "in stock" | `in_stock = true` |
| "Electronics category" | `category = "Electronics"` |
| "not from BrandX" | `brand != "BrandX"` |
| "between $50 and $100" | `price >= 50 AND price <= 100` |

---

## Common Issues

**Problem:** LLM outputs invalid JSON
- **Solution:** Add error handling in `parse_query`. Fall back to pure semantic search if parsing fails.

**Problem:** Filters don't match schema
- **Solution:** List available fields explicitly in the signature docstring.

**Problem:** Over-filtering returns no results
- **Solution:** Implement a fallback that removes filters one by one until results are found.

---

## When to Use Hierarchical RAG

**Use it when:**
- Users frequently specify constraints (price, date, category)
- Precise filtering is more important than fuzzy matching
- Your data has clear filterable attributes

**Don't use it when:**
- Queries are purely conceptual ("something relaxing")
- You want maximum recall over precision
- Filter extraction overhead isn't worth it

---

## Extending This Example

1. **OR filters** - "Electronics OR Office category"
2. **Fuzzy field matching** - Map "cheap" to `price < median`
3. **Filter suggestions** - "Did you mean under $200?"
4. **Learning from feedback** - Track which filters lead to purchases

---

## Conclusion

Hierarchical RAG adds precision to semantic search. Key concepts:

- **Pydantic models** define the filter structure
- **LLM parses** natural language into structured filters
- **Two-stage retrieval** - extract filters, then search
- **Fall back gracefully** when parsing fails

This pattern bridges the gap between "what users say" and "what databases need."

**Next:** [Tutorial 05 - Ticket Routing](../../support/05-ticket-routing/) to see Query Agent in action.

---

## Resources

- [Full implementation code](./implementation.py)
- [Weaviate Filters Documentation](https://weaviate.io/developers/weaviate/search/filters)
- [Pydantic Documentation](https://docs.pydantic.dev/)
