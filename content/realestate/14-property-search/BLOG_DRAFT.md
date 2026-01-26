# Build Smart Property Search with Hierarchical RAG

> Create a real estate search system that converts natural language queries into structured filters automatically.

**Pattern:** Hierarchical RAG | **Difficulty:** Intermediate | **Time:** 35 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate Filtering](https://weaviate.io/developers/weaviate/search/filters) | Complete guide to filter operations |
| [Hybrid Search + Filters](https://weaviate.io/developers/weaviate/search/hybrid) | Combining semantic search with filters |
| [Agentic RAG Patterns](https://weaviate.io/blog/what-is-agentic-rag) | Understanding hierarchical retrieval |
| [Vector Search for Real Estate](https://weaviate.io/blog/vector-search-use-cases) | Industry use cases |

---

## What You'll Learn

- How Hierarchical RAG converts natural language to structured queries
- Parsing search queries into semantic text and numeric filters
- Combining Weaviate filters with hybrid search
- Building intelligent property search experiences
- Using DSPy for structured query parsing

---

## Prerequisites

- Python 3.10+
- [Weaviate Cloud account](https://console.weaviate.cloud/) (free tier works)
- Anthropic API key (or OpenAI/Google alternative)
- Basic understanding of RAG patterns

---

## The Problem

Home buyers search using natural language:

- "Modern condo with ocean views under $2M"
- "Family home with 4+ bedrooms and a pool"
- "Investment property near universities"

These queries combine:
1. **Semantic requirements** (modern, ocean views, near universities)
2. **Numeric filters** (under $2M, 4+ bedrooms)
3. **Category filters** (condo, family home, investment property)

A simple vector search can't handle the numeric constraints. You need Hierarchical RAG to first parse the query, then apply appropriate filters.

---

## Architecture

```mermaid
flowchart TD
    A[Natural Language Query] --> B[DSPy Query Parser]
    B --> C[Extract Search Text]
    B --> D[Extract Max Price]
    B --> E[Extract Min Bedrooms]
    B --> F[Extract Property Type]
    C --> G[Build Weaviate Query]
    D --> G
    E --> G
    F --> G
    G --> H[Hybrid Search + Filters]
    H --> I[Properties Collection]
    I --> J[Ranked Results]
```

The Hierarchical RAG pattern uses an LLM to parse the query first (the "hierarchical" step), then applies structured filters to the vector search.

---

## Step-by-Step Implementation

### Step 1: Set Up Your Environment

```bash
pip install weaviate-client dspy-ai python-dotenv
```

Create a `.env` file:

```bash
WEAVIATE_URL=https://your-cluster.weaviate.network
WEAVIATE_API_KEY=your-weaviate-key
ANTHROPIC_API_KEY=your-anthropic-key
```

### Step 2: Create the Properties Collection

```python
import os
import json
import dspy
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from weaviate.classes.query import Filter
from dotenv import load_dotenv

load_dotenv()

def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )

def setup_collection(client):
    if not client.collections.exists("Properties"):
        client.collections.create(
            name="Properties",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="property_id", data_type=DataType.TEXT),
                Property(name="address", data_type=DataType.TEXT),
                Property(name="description", data_type=DataType.TEXT),
                Property(name="price", data_type=DataType.NUMBER),
                Property(name="property_type", data_type=DataType.TEXT),
                Property(name="bedrooms", data_type=DataType.INT),
                Property(name="bathrooms", data_type=DataType.NUMBER),
                Property(name="sqft", data_type=DataType.INT),
                Property(name="status", data_type=DataType.TEXT),
            ]
        )
```

**Key point:** The schema includes both text fields (for semantic search) and numeric fields (for filters).

### Step 3: Define the Query Parsing Signature

```python
class QueryParsing(dspy.Signature):
    """Parse property search query into structured components."""
    query: str = dspy.InputField()
    search_text: str = dspy.OutputField(desc="Semantic search terms")
    max_price: str = dspy.OutputField(desc="Max price or 'none'")
    min_bedrooms: str = dspy.OutputField(desc="Min bedrooms or 'none'")
    property_type: str = dspy.OutputField(desc="Type filter or 'none'")
```

**Key point:** The signature extracts both semantic search terms AND structured filter values. Using 'none' as a sentinel value handles optional filters cleanly.

### Step 4: Build the Property Search Agent

```python
class PropertySearchAgent:
    def __init__(self, client, model="claude-sonnet-4-5"):
        self.client = client
        self.model = dspy.LM(f"anthropic/{model}")

    def search(self, query: str, limit: int = 5) -> list[dict]:
        # STEP 1: Parse the query using LLM
        parser = dspy.ChainOfThought(QueryParsing)
        parsed = parser(query=query, lm=self.model)

        print(f"  Parsed search text: {parsed.search_text}")
        print(f"  Max price: {parsed.max_price}")
        print(f"  Min bedrooms: {parsed.min_bedrooms}")

        # STEP 2: Build Weaviate filters
        filters = []

        if parsed.max_price != "none":
            try:
                max_price = float(parsed.max_price.replace(",", "").replace("$", ""))
                filters.append(
                    Filter.by_property("price").less_or_equal(max_price)
                )
            except ValueError:
                pass  # Skip invalid price

        if parsed.min_bedrooms != "none":
            try:
                min_beds = int(parsed.min_bedrooms)
                filters.append(
                    Filter.by_property("bedrooms").greater_or_equal(min_beds)
                )
            except ValueError:
                pass  # Skip invalid bedroom count

        # Combine filters with AND logic
        weaviate_filter = Filter.all_of(filters) if filters else None

        # STEP 3: Execute hybrid search with filters
        props = self.client.collections.get("Properties")
        results = props.query.hybrid(
            query=parsed.search_text,
            filters=weaviate_filter,
            limit=limit
        )

        return [obj.properties for obj in results.objects]
```

**Key point:** The hierarchical approach first uses LLM parsing, then applies deterministic filters. This ensures numeric constraints are always respected.

### Step 5: Load Data and Test

```python
def load_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    props = client.collections.get("Properties")
    if props.aggregate.over_all(total_count=True).total_count == 0:
        with props.batch.dynamic() as batch:
            for p in data["properties"]:
                # Exclude nested/complex fields
                prop_data = {
                    k: v for k, v in p.items()
                    if k not in ["features", "lot_size", "year_built", "days_on_market"]
                }
                batch.add_object(properties=prop_data)

def main():
    print("=" * 60)
    print("Smart Property Search")
    print("=" * 60)

    client = get_client()
    setup_collection(client)
    load_data(client)

    agent = PropertySearchAgent(client)

    queries = [
        "Modern condo with ocean views",
        "Family home with at least 4 bedrooms under $1 million",
        "Investment property or multi-family",
    ]

    for q in queries:
        print(f"\nQuery: {q}\n")
        results = agent.search(q, limit=3)

        for p in results:
            print(f"  {p['address']}")
            print(f"  ${p['price']:,.0f} | {p['bedrooms']}bd/{p['bathrooms']}ba | {p.get('sqft', 'N/A')} sqft")
            print()
        print("-" * 60)

    client.close()

if __name__ == "__main__":
    main()
```

---

## Example Output

```
Query: Family home with at least 4 bedrooms under $1 million

  Parsed search text: family home spacious
  Max price: 1000000
  Min bedrooms: 4

  123 Oak Street, Suburbia
  $875,000 | 4bd/3ba | 2,800 sqft

  456 Maple Drive, Familytown
  $925,000 | 5bd/3.5ba | 3,200 sqft

------------------------------------------------------------

Query: Modern condo with ocean views

  Parsed search text: modern condo ocean views waterfront
  Max price: none
  Min bedrooms: none

  789 Seaside Tower #2401, Beach City
  $1,850,000 | 2bd/2ba | 1,450 sqft

  101 Pacific Heights #1802, Coastview
  $2,200,000 | 3bd/2.5ba | 1,800 sqft
```

---

## Common Issues

**Problem:** Price parsing fails for values like "$1.5M"
- **Solution:** Enhance the parsing logic to handle abbreviations. Convert "1.5M" to 1500000 before applying filters.

**Problem:** Filters are too restrictive, returning no results
- **Solution:** Make filters optional. If no results with filters, fall back to semantic-only search.

**Problem:** Query parser extracts wrong values
- **Solution:** Add examples to your DSPy signature or use few-shot prompting with property search examples.

---

## Extending This Example

1. **Location filtering** - Add neighborhood or ZIP code filters
2. **Feature matching** - Filter by amenities (pool, garage, etc.)
3. **Sort options** - Allow sorting by price, size, or days on market
4. **Saved searches** - Store query patterns for alerts on new listings

---

## Conclusion

You've built a Hierarchical RAG system for property search that demonstrates:

- **Query parsing** extracts structured filters from natural language
- **Hybrid search + filters** combines semantic matching with numeric constraints
- **DSPy signatures** ensure consistent query parsing
- **Layered approach** (LLM first, then filters) handles complex queries

**Next:** [Tutorial 15 - Buyer Preferences Memory](../15-buyer-preferences/) to learn how to remember and apply buyer preferences over time.

---

## Resources

- [Full implementation code](./implementation.py)
- [Weaviate Filter Docs](https://weaviate.io/developers/weaviate/search/filters)
- [Hybrid Search Docs](https://weaviate.io/developers/weaviate/search/hybrid)
- [DSPy Documentation](https://dspy.ai/)
