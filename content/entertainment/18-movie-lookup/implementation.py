"""
Tutorial 18: Quick Movie Lookup with Query Agent
===============================================
Fast movie searches using Weaviate Query Agent.

Run: python implementation.py
"""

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

def main():
    print("=" * 60)
    print("Tutorial 18: Quick Movie Lookup")
    print("=" * 60)

    client = get_client()
    setup_and_load(client)

    agent = QueryAgent(client=client, collections=["Movies"])

    queries = [
        "Find sci-fi movies from 2024",
        "What movies did Jordan Peele direct?",
        "Show me highly rated dramas",
    ]

    for q in queries:
        print(f"\n🔍 {q}")
        try:
            results = agent.search(q)
            for obj in results.objects[:3]:
                p = obj.properties
                print(f"  🎬 {p['title']} ({p['year']}) - {p['rating']}/10")
        except Exception as e:
            print(f"  Error: {e}")

    client.close()

if __name__ == "__main__":
    main()
