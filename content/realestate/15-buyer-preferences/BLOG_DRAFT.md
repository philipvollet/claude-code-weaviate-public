# Build a Buyer Preference Memory Agent

> Create a real estate assistant that remembers buyer preferences across sessions for personalized property recommendations.

**Pattern:** Memory Agent | **Difficulty:** Intermediate | **Time:** 35 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate for Memory](https://weaviate.io/blog/what-is-agentic-rag) | Using vector DB for agent memory |
| [Personalization with Vectors](https://weaviate.io/blog/vector-search-use-cases) | Building personalized experiences |
| [Filtering by User](https://weaviate.io/developers/weaviate/search/filters) | User-specific data retrieval |
| [Building AI Agents](https://weaviate.io/blog/ai-agents) | Agent architecture patterns |

---

## What You'll Learn

- How to implement the Memory Pattern with Weaviate
- Storing and retrieving user preferences over time
- Enhancing search queries with remembered context
- Building personalized recommendation systems
- Managing long-term client relationships with AI

---

## Prerequisites

- Python 3.10+
- [Weaviate Cloud account](https://console.weaviate.cloud/) (free tier works)
- Anthropic API key (or OpenAI/Google alternative)
- Completed [Tutorial 14 - Property Search](../14-property-search/) recommended

---

## The Problem

Real estate agents build relationships with buyers over time. They remember:

- "Sarah prefers modern architecture"
- "The Johnson family needs at least 4 bedrooms"
- "Mike's budget is around $800k"

Traditional search systems start fresh every session. You need a Memory Agent that:

1. Stores buyer preferences in a vector database
2. Retrieves relevant preferences for each query
3. Enhances search with remembered context
4. Builds increasingly personalized recommendations

---

## Architecture

```mermaid
flowchart TD
    A[Buyer Query] --> B[Memory Agent]
    B --> C[Retrieve Preferences]
    C --> D[BuyerMemory Collection]
    D --> E[Buyer's Stored Preferences]
    E --> F[Enhance Query]
    A --> F
    F --> G[Enhanced Search]
    G --> H[Properties Collection]
    H --> I[Personalized Results]

    J[New Preference] --> K[Store Preference]
    K --> D
```

The Memory Agent uses a separate collection to store buyer preferences. Each query is enhanced with retrieved preferences before searching properties.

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

### Step 2: Create Two Collections

```python
import os
import json
from datetime import datetime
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

def setup_collections(client):
    # Properties collection
    if not client.collections.exists("Properties"):
        client.collections.create(
            name="Properties",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="address", data_type=DataType.TEXT),
                Property(name="description", data_type=DataType.TEXT),
                Property(name="price", data_type=DataType.NUMBER),
                Property(name="bedrooms", data_type=DataType.INT),
            ]
        )

    # Memory collection for buyer preferences
    if not client.collections.exists("BuyerMemory"):
        client.collections.create(
            name="BuyerMemory",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="buyer_id", data_type=DataType.TEXT),
                Property(name="preference", data_type=DataType.TEXT),
                Property(name="preference_type", data_type=DataType.TEXT),
                Property(name="created_at", data_type=DataType.TEXT),
            ]
        )
```

**Key point:** The `BuyerMemory` collection stores preferences as vectorized text, enabling semantic retrieval of relevant preferences.

### Step 3: Build the Preference Agent

```python
class BuyerPreferenceAgent:
    def __init__(self, client, buyer_id: str, model="claude-sonnet-4-5"):
        self.client = client
        self.buyer_id = buyer_id
        self.model = dspy.LM(f"anthropic/{model}")

    def get_preferences(self) -> list[str]:
        """Retrieve all stored preferences for this buyer."""
        memory = self.client.collections.get("BuyerMemory")
        results = memory.query.fetch_objects(
            filters=Filter.by_property("buyer_id").equal(self.buyer_id),
            limit=10
        )
        return [obj.properties["preference"] for obj in results.objects]

    def store_preference(self, preference: str, pref_type: str = "general"):
        """Store a new preference for this buyer."""
        memory = self.client.collections.get("BuyerMemory")
        memory.data.insert({
            "buyer_id": self.buyer_id,
            "preference": preference,
            "preference_type": pref_type,
            "created_at": datetime.now().isoformat()
        })
        print(f"  Stored: {preference}")

    def recommend(self, query: str) -> list[dict]:
        """Get recommendations enhanced with buyer preferences."""
        # Retrieve buyer's preferences
        prefs = self.get_preferences()
        pref_context = " ".join(prefs) if prefs else ""

        print(f"  Using {len(prefs)} stored preferences")

        # Enhance query with preferences
        enhanced_query = f"{query} {pref_context}".strip()

        # Search properties with enhanced query
        props = self.client.collections.get("Properties")
        results = props.query.hybrid(query=enhanced_query, limit=3)

        return [obj.properties for obj in results.objects]
```

**Key point:** The `recommend` method combines the current query with all stored preferences, creating a personalized search experience.

### Step 4: Load Data and Test

```python
def load_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    props = client.collections.get("Properties")
    if props.aggregate.over_all(total_count=True).total_count == 0:
        with props.batch.dynamic() as batch:
            for p in data["properties"]:
                batch.add_object(properties={
                    "address": p["address"],
                    "description": p["description"],
                    "price": p["price"],
                    "bedrooms": p["bedrooms"]
                })

def main():
    print("=" * 60)
    print("Buyer Preference Memory Agent")
    print("=" * 60)

    client = get_client()
    setup_collections(client)
    load_data(client)

    # Create agent for a specific buyer
    agent = BuyerPreferenceAgent(client, "BUYER-001")

    # Store preferences (simulating multiple sessions)
    print("\nStoring buyer preferences...")
    agent.store_preference("Prefers modern architecture", "style")
    agent.store_preference("Wants home office space", "feature")
    agent.store_preference("Budget around $1 million", "budget")
    agent.store_preference("Needs good school district", "location")

    # Get personalized recommendations
    print("\nGetting personalized recommendations...\n")
    results = agent.recommend("Show me available properties")

    for p in results:
        print(f"  {p['address']}")
        print(f"  ${p['price']:,.0f} | {p['bedrooms']}bd")
        print(f"  {p['description'][:100]}...")
        print()

    # Show stored preferences
    print("Stored preferences for this buyer:")
    for pref in agent.get_preferences():
        print(f"  - {pref}")

    client.close()

if __name__ == "__main__":
    main()
```

---

## Example Output

```
Buyer Preference Memory Agent
============================================================

Storing buyer preferences...
  Stored: Prefers modern architecture
  Stored: Wants home office space
  Stored: Budget around $1 million
  Stored: Needs good school district

Getting personalized recommendations...

  Using 4 stored preferences

  789 Contemporary Lane, Modernville
  $925,000 | 4bd
  Stunning modern home with floor-to-ceiling windows, dedicated
  home office, and located in top-rated school district...

  456 Architect Way, Designtown
  $1,050,000 | 3bd
  Award-winning modern design with open floor plan, home office
  nook, walking distance to elementary school...

  123 Innovation Drive, Techburb
  $875,000 | 4bd
  Sleek contemporary home featuring smart home technology,
  convertible office space, excellent schools nearby...

Stored preferences for this buyer:
  - Prefers modern architecture
  - Wants home office space
  - Budget around $1 million
  - Needs good school district
```

---

## Common Issues

**Problem:** Preferences not affecting search results
- **Solution:** Ensure preferences are stored as rich, descriptive text. "modern" works better as "Prefers modern contemporary architecture with clean lines".

**Problem:** Too many preferences diluting relevance
- **Solution:** Limit retrieved preferences to the most recent or most relevant. Use semantic search on the memory collection.

**Problem:** Preferences from different buyers mixing
- **Solution:** Always filter by `buyer_id`. Consider adding session IDs for multi-session tracking.

---

## Extending This Example

1. **Preference learning** - Automatically extract preferences from conversation history
2. **Preference decay** - Weight recent preferences higher than older ones
3. **Negative preferences** - Track "dislikes" to filter out unwanted properties
4. **Preference categories** - Search only relevant preference types (budget vs. style)

---

## Conclusion

You've built a Memory Agent that demonstrates:

- **Persistent memory** stores preferences across sessions
- **Query enhancement** personalizes search with remembered context
- **Vector-based storage** enables semantic preference retrieval
- **User-specific filtering** keeps buyer data separate

**Next:** [Tutorial 16 - Movie Recommender](../../entertainment/16-movie-recommender/) to learn the Elysia Framework for decision-tree orchestration.

---

## Resources

- [Full implementation code](./implementation.py)
- [Weaviate Filter Docs](https://weaviate.io/developers/weaviate/search/filters)
- [Hybrid Search Docs](https://weaviate.io/developers/weaviate/search/hybrid)
- [DSPy Documentation](https://dspy.ai/)
