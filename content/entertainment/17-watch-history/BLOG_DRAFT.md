# Build Personalized Recommendations with Watch History Memory

> Create a recommendation system that tracks viewing history and provides "because you watched" style suggestions.

**Pattern:** Memory Agent | **Difficulty:** Intermediate | **Time:** 35 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate for Memory](https://weaviate.io/blog/what-is-agentic-rag) | Using vector DB for agent memory |
| [Personalization Patterns](https://weaviate.io/blog/vector-search-use-cases) | Building personalized experiences |
| [Filtering by User](https://weaviate.io/developers/weaviate/search/filters) | User-specific data retrieval |
| [Hybrid Search](https://weaviate.io/developers/weaviate/search/hybrid) | Combining semantic and keyword search |

---

## What You'll Learn

- How to implement Memory Agents for entertainment platforms
- Tracking watch history with like/dislike signals
- Building "because you watched X" recommendation logic
- Avoiding repeat recommendations
- Personalizing results based on viewing patterns

---

## Prerequisites

- Python 3.10+
- [Weaviate Cloud account](https://console.weaviate.cloud/) (free tier works)
- Anthropic API key (or OpenAI/Google alternative)
- Completed [Tutorial 16 - Movie Recommender](../16-movie-recommender/) recommended

---

## The Problem

Generic recommendations don't engage users. Streaming platforms succeed by personalizing:

- "Because you watched The Matrix" → More sci-fi thrillers
- Avoid showing movies they've already seen
- Weight recent likes higher than older ones
- Track dislikes to avoid similar content

You need a Memory Agent that stores viewing history and uses it to enhance recommendations.

---

## Architecture

```mermaid
flowchart TD
    A[User Request] --> B[Memory Agent]
    B --> C[Get Watch History]
    C --> D[WatchHistory Collection]
    D --> E[Liked Movies List]
    D --> F[Watched Movies List]
    E --> G[Build Enhanced Query]
    A --> G
    G --> H[Search Movies]
    H --> I[Movies Collection]
    I --> J[Filter Already Watched]
    F --> J
    J --> K[Personalized Results]

    L[Mark Watched] --> M[Store in History]
    M --> D
```

The Memory Agent maintains a WatchHistory collection that tracks what each user has seen and whether they liked it.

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
    # Movies collection
    if not client.collections.exists("Movies"):
        client.collections.create(
            name="Movies",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="title", data_type=DataType.TEXT),
                Property(name="description", data_type=DataType.TEXT),
                Property(name="rating", data_type=DataType.NUMBER),
            ]
        )

    # Watch history collection
    if not client.collections.exists("WatchHistory"):
        client.collections.create(
            name="WatchHistory",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="user_id", data_type=DataType.TEXT),
                Property(name="movie_title", data_type=DataType.TEXT),
                Property(name="liked", data_type=DataType.BOOL),
                Property(name="watched_at", data_type=DataType.TEXT),
            ]
        )
```

**Key point:** The `WatchHistory` collection stores the `liked` boolean to distinguish positive from negative signals.

### Step 3: Build the Personalized Recommender

```python
class PersonalizedRecommender:
    def __init__(self, client, user_id: str, model="claude-sonnet-4-5"):
        self.client = client
        self.user_id = user_id
        self.model = dspy.LM(f"anthropic/{model}")

    def mark_watched(self, title: str, liked: bool = True):
        """Record that a user watched a movie."""
        history = self.client.collections.get("WatchHistory")
        history.data.insert({
            "user_id": self.user_id,
            "movie_title": title,
            "liked": liked,
            "watched_at": datetime.now().isoformat()
        })
        print(f"  Recorded: {title} ({'liked' if liked else 'disliked'})")

    def get_watch_history(self) -> list[dict]:
        """Get user's complete watch history."""
        history = self.client.collections.get("WatchHistory")
        results = history.query.fetch_objects(
            filters=Filter.by_property("user_id").equal(self.user_id),
            limit=20
        )
        return [obj.properties for obj in results.objects]

    def recommend(self, mood: str = "") -> list[dict]:
        """Get personalized recommendations."""
        # Get watch history
        history = self.get_watch_history()
        watched_titles = [h["movie_title"] for h in history]
        liked_titles = [h["movie_title"] for h in history if h.get("liked")]

        print(f"  Using {len(liked_titles)} liked movies for personalization")

        # Build enhanced query from liked movies
        if liked_titles:
            # Search for movies similar to recent likes
            query = f"Similar to: {', '.join(liked_titles[-3:])} {mood}".strip()
        else:
            query = mood or "highly rated popular movies"

        # Search movies
        movies = self.client.collections.get("Movies")
        results = movies.query.hybrid(query=query, limit=10)

        # Filter out already watched
        recommendations = []
        for obj in results.objects:
            if obj.properties["title"] not in watched_titles:
                recommendations.append(obj.properties)
            if len(recommendations) >= 5:
                break

        return recommendations
```

**Key point:** The `recommend` method uses liked movies to build the search query and filters out already-watched titles.

### Step 4: Load Data and Test

```python
def load_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    movies = client.collections.get("Movies")
    if movies.aggregate.over_all(total_count=True).total_count == 0:
        with movies.batch.dynamic() as batch:
            for m in data["movies"]:
                batch.add_object(properties={
                    "title": m["title"],
                    "description": m["description"],
                    "rating": m["rating"]
                })

def main():
    print("=" * 60)
    print("Personalized Watch History")
    print("=" * 60)

    client = get_client()
    setup_collections(client)
    load_data(client)

    recommender = PersonalizedRecommender(client, "USER-001")

    # Simulate watch history
    print("\nRecording watch history...")
    recommender.mark_watched("The Last Algorithm", liked=True)
    recommender.mark_watched("Thunder Squad", liked=False)
    recommender.mark_watched("Starbound", liked=True)

    # Get personalized recommendations
    print("\nGetting personalized recommendations...\n")
    recs = recommender.recommend("something exciting")

    print("Because you liked sci-fi thrillers:")
    for r in recs:
        print(f"  {r['title']} ({r['rating']}/10)")

    # Show history
    print("\nYour watch history:")
    for h in recommender.get_watch_history():
        emoji = "+" if h.get("liked") else "-"
        print(f"  [{emoji}] {h['movie_title']}")

    client.close()

if __name__ == "__main__":
    main()
```

---

## Example Output

```
Personalized Watch History
============================================================

Recording watch history...
  Recorded: The Last Algorithm (liked)
  Recorded: Thunder Squad (disliked)
  Recorded: Starbound (liked)

Getting personalized recommendations...

  Using 2 liked movies for personalization

Because you liked sci-fi thrillers:
  Quantum Paradox (8.7/10)
  Digital Dreams (8.4/10)
  Neon Nights (8.3/10)
  Code Zero (8.1/10)
  The Signal (7.9/10)

Your watch history:
  [+] The Last Algorithm
  [-] Thunder Squad
  [+] Starbound
```

---

## Common Issues

**Problem:** Recommendations include already-watched movies
- **Solution:** Verify the filter is matching exact titles. Use `watched_titles` set for O(1) lookup.

**Problem:** Personalization not working
- **Solution:** Ensure liked movies are being stored with `liked=True`. Check that the query includes liked titles.

**Problem:** Too few recommendations after filtering
- **Solution:** Increase the initial search limit (e.g., `limit=20`) to have more candidates after filtering.

---

## Extending This Example

1. **Dislike filtering** - Use disliked movies to exclude similar content
2. **Time weighting** - Weight recent watches higher than older ones
3. **Genre extraction** - Extract genres from liked movies for better matching
4. **Collaborative filtering** - Find users with similar taste for recommendations

---

## Conclusion

You've built a Memory Agent that demonstrates:

- **Watch history storage** persists user viewing data
- **Like/dislike signals** inform recommendation quality
- **Query enhancement** uses liked movies for personalization
- **Already-watched filtering** prevents repeat recommendations

**Next:** [Tutorial 18 - Movie Lookup](../18-movie-lookup/) to learn Weaviate's Query Agent for fast structured queries.

---

## Resources

- [Full implementation code](./implementation.py)
- [Weaviate Filter Docs](https://weaviate.io/developers/weaviate/search/filters)
- [Hybrid Search Docs](https://weaviate.io/developers/weaviate/search/hybrid)
- [DSPy Documentation](https://dspy.ai/)
