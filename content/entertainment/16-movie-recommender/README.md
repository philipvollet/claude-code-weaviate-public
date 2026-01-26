# Tutorial 16: Movie Recommendation Bot with Elysia

> Build a recommendation system using Elysia's decision tree framework

## What You'll Learn
- Elysia framework for agent orchestration
- Decision tree-based tool selection
- Movie/show recommendations
- Async tool execution

## Elysia Basics

```python
import elysia

elysia.configure(
    base_model="claude-sonnet-4-5",
    base_provider="anthropic"
)

tree = elysia.Tree("movie_bot")

@elysia.tool
async def search_movies(query: str) -> str:
    # Search implementation
    pass

response, metadata = tree("Recommend a good sci-fi thriller")
```

---

*Full implementation in [implementation.py](./implementation.py)*
