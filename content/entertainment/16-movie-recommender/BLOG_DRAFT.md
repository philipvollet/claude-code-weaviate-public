# Build a Movie Recommendation Bot with Elysia Framework

> Create an intelligent movie recommendation system using Elysia's decision tree orchestration for smart tool selection.

**Pattern:** Elysia Framework | **Difficulty:** Intermediate | **Time:** 35 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Elysia Framework](https://github.com/weaviate/elysia) | Weaviate's agent orchestration framework |
| [Weaviate Hybrid Search](https://weaviate.io/developers/weaviate/search/hybrid) | Semantic + keyword search for recommendations |
| [Building AI Agents](https://weaviate.io/blog/ai-agents) | Comprehensive agent architecture guide |
| [DSPy Documentation](https://dspy.ai/) | Fallback implementation pattern |

---

## What You'll Learn

- How to use the Elysia framework for agent orchestration
- Building decision tree-based tool selection
- Creating movie search and recommendation tools
- Async tool execution patterns
- Fallback implementations when Elysia isn't available

---

## Prerequisites

- Python 3.10+
- [Weaviate Cloud account](https://console.weaviate.cloud/) (free tier works)
- Anthropic API key (or OpenAI/Google alternative)
- Basic understanding of async Python (optional)

---

## The Problem

Movie recommendation systems need to handle different types of queries:

- "I want something thrilling with sci-fi elements" (mood-based search)
- "What are the top rated movies?" (popularity/rating query)
- "Tell me about The Matrix" (specific movie lookup)

Each query type requires different tools. The Elysia framework provides decision tree-based orchestration to select and execute the right tool automatically.

---

## Architecture

```mermaid
flowchart TD
    A[User Query] --> B[Elysia Tree]
    B --> C{Decision Tree}
    C -->|Mood/Genre| D[search_movies]
    C -->|Specific Title| E[get_movie_details]
    C -->|Top Lists| F[get_top_rated]
    D --> G[Movies Collection]
    E --> G
    F --> G
    G --> H[Response]
```

Elysia's decision tree automatically routes queries to the appropriate tool based on intent analysis.

---

## Step-by-Step Implementation

### Step 1: Set Up Your Environment

```bash
pip install weaviate-client dspy-ai python-dotenv
pip install elysia  # Optional: Elysia framework
```

Create a `.env` file:

```bash
WEAVIATE_URL=https://your-cluster.weaviate.network
WEAVIATE_API_KEY=your-weaviate-key
ANTHROPIC_API_KEY=your-anthropic-key
```

### Step 2: Create the Movies Collection

```python
import os
import json
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from dotenv import load_dotenv

load_dotenv()

def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )

def setup_collection(client):
    if not client.collections.exists("Movies"):
        client.collections.create(
            name="Movies",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="movie_id", data_type=DataType.TEXT),
                Property(name="title", data_type=DataType.TEXT),
                Property(name="description", data_type=DataType.TEXT),
                Property(name="year", data_type=DataType.INT),
                Property(name="rating", data_type=DataType.NUMBER),
                Property(name="director", data_type=DataType.TEXT),
            ]
        )
```

### Step 3: Define the Tool Functions

```python
_client = None  # Global reference

def search_movies(query: str, limit: int = 5) -> str:
    """Search movies by description, genre, or mood."""
    movies = _client.collections.get("Movies")
    results = movies.query.hybrid(query=query, limit=limit)
    output = []
    for obj in results.objects:
        p = obj.properties
        output.append(
            f"  {p['title']} ({p['year']}) - {p['rating']}/10\n"
            f"  {p['description'][:100]}..."
        )
    return "\n\n".join(output) if output else "No movies found"

def get_movie_details(title: str) -> str:
    """Get full details for a specific movie."""
    movies = _client.collections.get("Movies")
    results = movies.query.hybrid(query=title, limit=1)
    if results.objects:
        p = results.objects[0].properties
        return (
            f"{p['title']} ({p['year']})\n"
            f"Rating: {p['rating']}/10\n"
            f"Director: {p['director']}\n\n"
            f"{p['description']}"
        )
    return "Movie not found"

def get_top_rated(limit: int = 5) -> str:
    """Get top rated movies."""
    movies = _client.collections.get("Movies")
    results = movies.query.fetch_objects(limit=20)
    sorted_movies = sorted(
        results.objects,
        key=lambda x: x.properties.get('rating', 0),
        reverse=True
    )[:limit]
    return "\n".join([
        f"  {m.properties['title']} - {m.properties['rating']}/10"
        for m in sorted_movies
    ])
```

### Step 4: Elysia Implementation (When Available)

```python
try:
    import elysia
    ELYSIA_AVAILABLE = True

    elysia.configure(
        base_model="claude-sonnet-4-5",
        base_provider="anthropic"
    )

    tree = elysia.Tree("movie_bot")

    @elysia.tool
    async def elysia_search_movies(query: str) -> str:
        return search_movies(query)

    @elysia.tool
    async def elysia_get_movie_details(title: str) -> str:
        return get_movie_details(title)

    @elysia.tool
    async def elysia_get_top_rated() -> str:
        return get_top_rated()

except ImportError:
    ELYSIA_AVAILABLE = False
```

### Step 5: DSPy Fallback Implementation

```python
import dspy

class MovieResponse(dspy.Signature):
    """Movie recommendation assistant."""
    query: str = dspy.InputField()
    tools: str = dspy.InputField()
    response: str = dspy.OutputField()
    tool: str = dspy.OutputField(desc="Tool to use or 'none'")
    tool_input: str = dspy.OutputField()

class MovieRecommender:
    def __init__(self, model="claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")
        self.tools = {
            "search_movies": search_movies,
            "get_movie_details": get_movie_details,
            "get_top_rated": get_top_rated,
        }

    def recommend(self, query: str) -> str:
        tools_desc = "\n".join([
            f"- {name}: {func.__doc__}"
            for name, func in self.tools.items()
        ])

        agent = dspy.ChainOfThought(MovieResponse)
        result = agent(query=query, tools=tools_desc, lm=self.model)

        if result.tool and result.tool != "none" and result.tool in self.tools:
            tool_result = self.tools[result.tool](result.tool_input)
            return f"{result.response}\n\n{tool_result}"
        return result.response
```

### Step 6: Run the Recommender

```python
def main():
    global _client

    print("=" * 60)
    print("Movie Recommendation Bot")
    print("=" * 60)

    _client = get_client()
    setup_collection(_client)
    load_data(_client)

    recommender = MovieRecommender()

    queries = [
        "I want to watch something thrilling with sci-fi elements",
        "What are the top rated movies?",
        "Tell me about The Last Algorithm",
        "Recommend a good comedy for tonight",
    ]

    for q in queries:
        print(f"\nQuery: {q}\n")
        response = recommender.recommend(q)
        print(response)
        print("-" * 60)

    _client.close()

if __name__ == "__main__":
    main()
```

---

## Example Output

```
Query: I want to watch something thrilling with sci-fi elements

I'll search for sci-fi thrillers for you!

  Quantum Paradox (2024) - 8.7/10
  A physicist discovers her experiments are creating alternate
  timelines, each with dangerous consequences...

  The Last Algorithm (2023) - 8.9/10
  In a world where AI controls everything, a rogue programmer
  must decide humanity's fate...

  Starbound (2024) - 8.5/10
  An interstellar rescue mission goes wrong when the crew
  discovers they're not alone...

------------------------------------------------------------

Query: What are the top rated movies?

Here are the highest rated movies in the collection:

  The Last Algorithm - 8.9/10
  Quantum Paradox - 8.7/10
  Starbound - 8.5/10
  Digital Dreams - 8.4/10
  Neon Nights - 8.3/10
```

---

## Common Issues

**Problem:** Elysia not installed
- **Solution:** The implementation includes a DSPy fallback. Install Elysia with `pip install elysia` for the full framework experience.

**Problem:** Tool selection is inconsistent
- **Solution:** Review tool docstrings to ensure they clearly describe when each tool should be used.

**Problem:** Search returns irrelevant movies
- **Solution:** Enhance movie descriptions in your data. Hybrid search needs rich text for semantic matching.

---

## Extending This Example

1. **Genre filtering** - Add genre as a filterable property
2. **Similar movies** - Create a tool that finds movies similar to a given title
3. **Mood mapping** - Map user moods to genres (e.g., "relaxing" → "comedy, drama")
4. **Multi-turn conversation** - Remember context from previous recommendations

---

## Conclusion

You've built a movie recommendation system that demonstrates:

- **Elysia framework** provides decision tree-based orchestration
- **Multiple tools** handle different query types
- **Fallback patterns** ensure the system works without Elysia
- **Hybrid search** enables semantic movie matching

**Next:** [Tutorial 17 - Watch History Memory](../17-watch-history/) to learn how to personalize recommendations with viewing history.

---

## Resources

- [Full implementation code](./implementation.py)
- [Elysia Framework](https://github.com/weaviate/elysia)
- [Weaviate Hybrid Search](https://weaviate.io/developers/weaviate/search/hybrid)
- [DSPy Documentation](https://dspy.ai/)
