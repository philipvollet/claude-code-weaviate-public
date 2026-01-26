"""
Tutorial 16: Movie Recommendation Bot with Elysia
================================================
Recommendation system using Elysia framework.

Run: python implementation.py
"""

import os
import json
import asyncio
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from dotenv import load_dotenv

load_dotenv()

_client = None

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

def load_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    movies = client.collections.get("Movies")
    if movies.aggregate.over_all(total_count=True).total_count == 0:
        with movies.batch.dynamic() as batch:
            for m in data["movies"]:
                movie_data = {k: v for k, v in m.items() if k not in ["genre", "cast", "runtime_minutes", "language", "content_rating"]}
                batch.add_object(properties=movie_data)

# Since Elysia may not be installed, provide alternative implementation
try:
    import elysia
    ELYSIA_AVAILABLE = True
except ImportError:
    ELYSIA_AVAILABLE = False
    import dspy

def search_movies(query: str, limit: int = 5) -> str:
    """Search movies by description, genre, or mood."""
    movies = _client.collections.get("Movies")
    results = movies.query.hybrid(query=query, limit=limit)
    output = []
    for obj in results.objects:
        p = obj.properties
        output.append(f"🎬 {p['title']} ({p['year']}) - {p['rating']}/10\n   {p['description'][:100]}...")
    return "\n\n".join(output) if output else "No movies found"

def get_movie_details(title: str) -> str:
    """Get full details for a specific movie."""
    movies = _client.collections.get("Movies")
    results = movies.query.hybrid(query=title, limit=1)
    if results.objects:
        p = results.objects[0].properties
        return f"🎬 {p['title']} ({p['year']})\nRating: {p['rating']}/10\nDirector: {p['director']}\n\n{p['description']}"
    return "Movie not found"

def get_top_rated(limit: int = 5) -> str:
    """Get top rated movies."""
    movies = _client.collections.get("Movies")
    results = movies.query.fetch_objects(limit=20)
    sorted_movies = sorted(results.objects, key=lambda x: x.properties.get('rating', 0), reverse=True)[:limit]
    return "\n".join([f"⭐ {m.properties['title']} - {m.properties['rating']}/10" for m in sorted_movies])

# DSPy fallback implementation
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
        tools_desc = "\n".join([f"- {n}: {f.__doc__}" for n, f in self.tools.items()])

        agent = dspy.ChainOfThought(MovieResponse)
        result = agent(query=query, tools=tools_desc, lm=self.model)

        if result.tool and result.tool != "none" and result.tool in self.tools:
            tool_result = self.tools[result.tool](result.tool_input)
            return f"{result.response}\n\n{tool_result}"
        return result.response

def main():
    global _client

    print("=" * 60)
    print("Tutorial 16: Movie Recommendation Bot")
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
        print(f"\n🎬 Query: {q}\n")
        response = recommender.recommend(q)
        print(response)
        print("-" * 60)

    _client.close()

if __name__ == "__main__":
    main()
