"""
Tutorial 17: Personalized Watch History
======================================
Track preferences and provide personalized recommendations.

Run: python implementation.py
"""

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

_client = None

def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )

def setup_collections(client):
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

class PersonalizedRecommender:
    def __init__(self, user_id: str, model="claude-sonnet-4-5"):
        self.user_id = user_id
        self.model = dspy.LM(f"anthropic/{model}")

    def mark_watched(self, title: str, liked: bool = True):
        history = _client.collections.get("WatchHistory")
        history.data.insert({
            "user_id": self.user_id,
            "movie_title": title,
            "liked": liked,
            "watched_at": datetime.now().isoformat()
        })

    def get_watch_history(self) -> list[dict]:
        history = _client.collections.get("WatchHistory")
        results = history.query.fetch_objects(
            filters=Filter.by_property("user_id").equal(self.user_id),
            limit=20
        )
        return [obj.properties for obj in results.objects]

    def recommend(self, mood: str = "") -> list[dict]:
        # Get watch history for context
        history = self.get_watch_history()
        watched_titles = [h["movie_title"] for h in history]
        liked_titles = [h["movie_title"] for h in history if h.get("liked")]

        # Build recommendation query
        if liked_titles:
            # Find similar to liked movies
            query = f"Similar to: {', '.join(liked_titles[-3:])} {mood}".strip()
        else:
            query = mood or "highly rated popular movies"

        movies = _client.collections.get("Movies")
        results = movies.query.hybrid(query=query, limit=10)

        # Filter out already watched
        recommendations = []
        for obj in results.objects:
            if obj.properties["title"] not in watched_titles:
                recommendations.append(obj.properties)
            if len(recommendations) >= 5:
                break

        return recommendations

def main():
    global _client

    print("=" * 60)
    print("Tutorial 17: Personalized Watch History")
    print("=" * 60)

    _client = get_client()
    setup_collections(_client)
    load_data(_client)

    recommender = PersonalizedRecommender("USER-001")

    # Simulate watch history
    print("\n📺 Recording watch history...")
    recommender.mark_watched("The Last Algorithm", liked=True)
    recommender.mark_watched("Thunder Squad", liked=False)
    recommender.mark_watched("Starbound", liked=True)

    # Get personalized recommendations
    print("\n🎬 Getting personalized recommendations...\n")
    recs = recommender.recommend("something exciting")

    print("Because you liked sci-fi thrillers:")
    for r in recs:
        print(f"  ⭐ {r['title']} ({r['rating']}/10)")

    # Show history
    print("\n📋 Your watch history:")
    for h in recommender.get_watch_history():
        emoji = "👍" if h.get("liked") else "👎"
        print(f"  {emoji} {h['movie_title']}")

    _client.close()

if __name__ == "__main__":
    main()
