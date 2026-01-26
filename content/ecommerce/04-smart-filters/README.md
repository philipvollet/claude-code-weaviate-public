# Tutorial 04: Natural Language Product Filters

> Build a Hierarchical RAG system that converts natural language to Weaviate filters

## What You'll Learn
- How Hierarchical RAG pattern works
- Converting natural language to structured filters
- Using Pydantic models with LLMs for structured output
- Combining semantic search with precise filtering

## Prerequisites
- Completed Tutorials 01-03
- Understanding of Weaviate filters
- Python 3.9+

## The Pattern: Hierarchical RAG

Hierarchical RAG uses nested agents to handle complex queries. An outer agent understands intent, while an inner agent constructs precise database queries with filters.

```
"Headphones under $200 with good ratings"
    ↓
[Outer Agent: Intent Analysis]
    ↓
[Inner Agent: Query Construction]
    ↓
{ search: "headphones", filters: { price < 200, rating > 4 } }
    ↓
[Weaviate Filtered Search]
```

**When to use Hierarchical RAG:**
- Complex queries with multiple constraints
- Natural language filter expressions
- When users combine "what" (semantic) with "which" (filters)

## Architecture

```mermaid
flowchart TD
    A[User: Headphones under $200] --> B[Outer Router]
    B --> C{Complex Query?}
    C -->|Yes| D[Query Agent]
    D --> E[Extract Filters]
    E --> F[Build Weaviate Query]
    F --> G[Hybrid Search + Filters]
    C -->|No| H[Simple Search]
    G --> I[Return Results]
    H --> I
```

## Implementation

### Step 1: Define Filter Models

```python
from pydantic import BaseModel, Field
from typing import Optional, Literal

class SearchFilter(BaseModel):
    """Structured filter for Weaviate queries."""

    field: str = Field(description="Property to filter on")
    operator: Literal["equal", "greater_than", "less_than", "contains"] = Field(
        description="Comparison operator"
    )
    value: str | int | float | bool = Field(description="Value to compare")


class SearchQuery(BaseModel):
    """Complete search specification."""

    search_text: str = Field(description="Semantic search query")
    filters: list[SearchFilter] = Field(
        default_factory=list,
        description="Filters to apply"
    )
    limit: int = Field(default=5, description="Max results")
```

### Step 2: Define Query Construction Signature

```python
import dspy

class QueryConstruction(dspy.Signature):
    """Convert natural language to structured search query."""

    user_query: str = dspy.InputField(desc="User's natural language query")
    available_fields: str = dspy.InputField(desc="Fields that can be filtered")

    search_text: str = dspy.OutputField(desc="Text for semantic search")
    filters_json: str = dspy.OutputField(desc="JSON array of filter objects")
```

### Step 3: Build Filter Conversion

```python
from weaviate.classes.query import Filter
import json

def build_weaviate_filters(filters: list[SearchFilter]) -> Filter | None:
    """Convert SearchFilter objects to Weaviate Filter."""

    if not filters:
        return None

    weaviate_filters = []

    for f in filters:
        prop = Filter.by_property(f.field)

        if f.operator == "equal":
            weaviate_filters.append(prop.equal(f.value))
        elif f.operator == "greater_than":
            weaviate_filters.append(prop.greater_than(f.value))
        elif f.operator == "less_than":
            weaviate_filters.append(prop.less_than(f.value))
        elif f.operator == "contains":
            weaviate_filters.append(prop.contains_any([f.value]))

    if len(weaviate_filters) == 1:
        return weaviate_filters[0]

    return Filter.all_of(weaviate_filters)
```

### Step 4: Build the Hierarchical Agent

```python
class HierarchicalRAGAgent:
    def __init__(self, model: str = "claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")
        self.available_fields = """
        - price (number): Product price in dollars
        - rating (number): Rating from 0-5
        - category (text): Product category
        - brand (text): Brand name
        - in_stock (boolean): Whether product is available
        """

    def search(self, query: str) -> list[dict]:
        """Execute a natural language search with filters."""

        # 1. Construct query
        constructor = dspy.ChainOfThought(QueryConstruction)
        result = constructor(
            user_query=query,
            available_fields=self.available_fields,
            lm=self.model
        )

        # 2. Parse filters
        try:
            filters_data = json.loads(result.filters_json)
            filters = [SearchFilter(**f) for f in filters_data]
        except:
            filters = []

        # 3. Build Weaviate filter
        weaviate_filter = build_weaviate_filters(filters)

        # 4. Execute search
        products = client.collections.get("Products")
        response = products.query.hybrid(
            query=result.search_text,
            filters=weaviate_filter,
            limit=5
        )

        return [obj.properties for obj in response.objects]
```

### Step 5: Test Complex Queries

```python
agent = HierarchicalRAGAgent()

queries = [
    "wireless headphones under $300",
    "highly rated kitchen appliances (4+ stars)",
    "office furniture from ErgoMax brand",
    "in-stock electronics between $100 and $500",
]

for query in queries:
    print(f"Query: {query}")
    results = agent.search(query)
    for r in results:
        print(f"  - {r['name']}: ${r['price']} ({r['rating']}/5)")
```

## Example Output

```
Query: wireless headphones under $300

Extracted filters:
  - price < 300
  - category = "Electronics" OR subcategory = "Audio"

Results:
  - ProSound Wireless Headphones X500: $249.99 (4.7/5)
  - SwiftCharge Power Bank 20000mAh: $79.99 (4.8/5)

Query: highly rated kitchen appliances (4+ stars)

Extracted filters:
  - category = "Home & Kitchen"
  - rating > 4

Results:
  - ChefPro Stand Mixer 6-Quart: $349.00 (4.9/5)
  - QuickCook Instant Pot 8-Quart: $119.00 (4.8/5)
  - AirPure HEPA Air Purifier: $189.00 (4.7/5)
```

## Advanced: Compound Filters

Handle OR conditions and nested logic:

```python
def build_weaviate_filters(filters: list[SearchFilter], logic: str = "AND"):
    if not filters:
        return None

    weaviate_filters = [convert_single_filter(f) for f in filters]

    if logic == "AND":
        return Filter.all_of(weaviate_filters)
    else:
        return Filter.any_of(weaviate_filters)
```

## Key Concepts

### Filter Operator Mapping

| Natural Language | Operator | Weaviate Method |
|-----------------|----------|-----------------|
| "under $X", "less than" | less_than | `.less_than()` |
| "over $X", "more than" | greater_than | `.greater_than()` |
| "exactly", "is" | equal | `.equal()` |
| "between X and Y" | range | `.greater_than() & .less_than()` |
| "contains", "includes" | contains | `.contains_any()` |

### Error Handling

Always handle filter parsing errors gracefully:

```python
try:
    filters = parse_filters(result.filters_json)
except (json.JSONDecodeError, ValidationError):
    # Fall back to simple search without filters
    filters = []
```

## Extending This Example

1. **Fuzzy matching**: Handle typos in brand/category names
2. **Range filters**: "between $100 and $200"
3. **Negation**: "not from Sony"
4. **Sorting**: "cheapest first", "highest rated"

## Resources

- [Weaviate Filters Reference](https://weaviate.io/developers/weaviate/search/filters)
- [Pydantic Documentation](https://docs.pydantic.dev/)

---

*Next domain: [Customer Support](../../support/05-ticket-routing/) with Query Agent*
