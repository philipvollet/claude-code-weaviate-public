# Build Quick Movie Lookup with Weaviate Query Agent

> Use Weaviate's built-in Query Agent for fast, natural language movie searches without custom tool definitions.

**Pattern:** Query Agent | **Difficulty:** Beginner | **Time:** 20 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Query Agent Docs](https://weaviate.io/developers/agents/query-agent) | Official Query Agent documentation |
| [Weaviate Agents](https://weaviate.io/developers/agents) | Overview of Weaviate's agentic services |
| [Natural Language Queries](https://weaviate.io/blog/what-is-agentic-rag) | Understanding agentic query patterns |
| [Collection Schema](https://weaviate.io/developers/weaviate/manage-data/collections) | Designing schemas for Query Agent |

---

## What You'll Learn

- How to use Weaviate's built-in Query Agent
- Natural language queries without custom tool definitions
- Automatic schema introspection for intelligent queries
- When to use Query Agent vs. custom agents

---

## Prerequisites

- Python 3.10+
- [Weaviate Cloud account](https://console.weaviate.cloud/) (free tier works)
- No LLM API key required (Query Agent uses Weaviate's built-in intelligence)

---

## The Problem

Building custom agents with tools, signatures, and orchestration requires significant setup. For many use cases, you just want to query your data naturally:

- "Find sci-fi movies from 2024"
- "What movies did Christopher Nolan direct?"
- "Show me highly rated dramas"

Weaviate's Query Agent handles these queries automatically by understanding your collection schema and translating natural language to efficient queries.

---

## Architecture

```mermaid
flowchart TD
    A[Natural Language Query] --> B[Query Agent]
    B --> C[Schema Introspection]
    C --> D[Movies Collection Schema]
    D --> E[Query Translation]
    E --> F{Query Type}
    F -->|Semantic| G[Vector Search]
    F -->|Filter| H[Property Filters]
    F -->|Hybrid| I[Combined Search]
    G --> J[Results]
    H --> J
    I --> J
```

The Query Agent introspects your collection schema and automatically decides the best query strategy.

---

## Step-by-Step Implementation

### Step 1: Set Up Your Environment

```bash
pip install weaviate-client python-dotenv
```

Create a `.env` file:

```bash
WEAVIATE_URL=https://your-cluster.weaviate.network
WEAVIATE_API_KEY=your-weaviate-key
```

**Note:** No LLM API key required - Query Agent uses Weaviate's built-in capabilities.

### Step 2: Create and Populate the Movies Collection

```python
import os
import json
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from weaviate.agents.query import QueryAgent
from dotenv import load_dotenv

load_dotenv()

def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )

def setup_and_load(client):
    if not client.collections.exists("Movies"):
        client.collections.create(
            name="Movies",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="title", data_type=DataType.TEXT),
                Property(name="description", data_type=DataType.TEXT),
                Property(name="year", data_type=DataType.INT),
                Property(name="rating", data_type=DataType.NUMBER),
                Property(name="director", data_type=DataType.TEXT),
            ]
        )

        with open("../data.json") as f:
            data = json.load(f)

        movies = client.collections.get("Movies")
        with movies.batch.dynamic() as batch:
            for m in data["movies"]:
                batch.add_object(properties={
                    "title": m["title"],
                    "description": m["description"],
                    "year": m["year"],
                    "rating": m["rating"],
                    "director": m["director"]
                })
```

**Key point:** The schema with clear property names (`title`, `year`, `director`) helps Query Agent understand what queries are possible.

### Step 3: Initialize the Query Agent

```python
# Initialize Query Agent for the Movies collection
agent = QueryAgent(
    client=client,
    collections=["Movies"]
)
```

**That's it!** No tools to define, no signatures to create, no LLM configuration. Query Agent introspects the schema and handles everything.

### Step 4: Query with Natural Language

```python
def main():
    print("=" * 60)
    print("Quick Movie Lookup with Query Agent")
    print("=" * 60)

    client = get_client()
    setup_and_load(client)

    # Initialize Query Agent
    agent = QueryAgent(client=client, collections=["Movies"])

    queries = [
        "Find sci-fi movies from 2024",
        "What movies did Jordan Peele direct?",
        "Show me highly rated dramas",
        "Movies with rating above 8.5",
    ]

    for q in queries:
        print(f"\nQuery: {q}")
        try:
            results = agent.search(q)
            for obj in results.objects[:3]:
                p = obj.properties
                print(f"  {p['title']} ({p['year']}) - {p['rating']}/10")
        except Exception as e:
            print(f"  Error: {e}")

    client.close()

if __name__ == "__main__":
    main()
```

---

## Example Output

```
Quick Movie Lookup with Query Agent
============================================================

Query: Find sci-fi movies from 2024

  Quantum Paradox (2024) - 8.7/10
  Starbound (2024) - 8.5/10
  Digital Dreams (2024) - 8.4/10

Query: What movies did Jordan Peele direct?

  Nope (2022) - 8.1/10
  Us (2019) - 7.8/10

Query: Show me highly rated dramas

  The Last Algorithm (2023) - 8.9/10
  Neon Nights (2023) - 8.3/10
  Code Zero (2024) - 8.1/10

Query: Movies with rating above 8.5

  The Last Algorithm (2023) - 8.9/10
  Quantum Paradox (2024) - 8.7/10
```

---

## When to Use Query Agent

**Use Query Agent when:**
- You want quick natural language search without setup
- Your queries map well to collection properties
- You don't need custom tool logic
- You want to prototype quickly

**Use Custom Agents when:**
- You need complex multi-step workflows
- You have custom business logic in tools
- You need to combine multiple collections in sophisticated ways
- You want fine-grained control over tool selection

---

## Common Issues

**Problem:** Query Agent not finding expected results
- **Solution:** Ensure your property names are clear and descriptive. "director" is better than "dir" for Query Agent to understand.

**Problem:** Filters not being applied
- **Solution:** Be explicit in your queries. "Movies from 2024" is clearer than "recent movies".

**Problem:** Import error for QueryAgent
- **Solution:** Update Weaviate client: `pip install -U weaviate-client`. Query Agent requires a recent version.

---

## Extending This Example

1. **Multi-collection queries** - Add `collections=["Movies", "TVShows"]` to query across collections
2. **Custom prompting** - Provide context to guide Query Agent's understanding
3. **Hybrid with custom tools** - Use Query Agent alongside custom tools for complex workflows

---

## Conclusion

You've used Weaviate's Query Agent to demonstrate:

- **Zero configuration** - No tools or signatures needed
- **Schema introspection** - Automatic understanding of your data
- **Natural language** - Queries work as you'd expect to ask them
- **Rapid prototyping** - Go from data to queries in minutes

**Next:** [Tutorial 19 - Docs Search Router](../../devtools/19-docs-search/) to learn how Router Agents work for developer documentation.

---

## Resources

- [Full implementation code](./implementation.py)
- [Query Agent Documentation](https://weaviate.io/developers/agents/query-agent)
- [Weaviate Agents Overview](https://weaviate.io/developers/agents)
