"""
Tutorial 15: Buyer Preference Memory Agent
=========================================
Remember buyer preferences for personalized recommendations.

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

class BuyerPreferenceAgent:
    def __init__(self, buyer_id: str, model="claude-sonnet-4-5"):
        self.buyer_id = buyer_id
        self.model = dspy.LM(f"anthropic/{model}")

    def get_preferences(self) -> list[str]:
        memory = _client.collections.get("BuyerMemory")
        results = memory.query.fetch_objects(
            filters=Filter.by_property("buyer_id").equal(self.buyer_id),
            limit=10
        )
        return [obj.properties["preference"] for obj in results.objects]

    def store_preference(self, preference: str, pref_type: str = "general"):
        memory = _client.collections.get("BuyerMemory")
        memory.data.insert({
            "buyer_id": self.buyer_id,
            "preference": preference,
            "preference_type": pref_type,
            "created_at": datetime.now().isoformat()
        })

    def recommend(self, query: str) -> list[dict]:
        # Get buyer preferences
        prefs = self.get_preferences()
        pref_context = " ".join(prefs) if prefs else ""

        # Combine query with preferences
        enhanced_query = f"{query} {pref_context}".strip()

        props = _client.collections.get("Properties")
        results = props.query.hybrid(query=enhanced_query, limit=3)

        return [obj.properties for obj in results.objects]

def main():
    global _client

    print("=" * 60)
    print("Tutorial 15: Buyer Preference Memory")
    print("=" * 60)

    _client = get_client()
    setup_collections(_client)
    load_data(_client)

    # Create agent for a buyer
    agent = BuyerPreferenceAgent("BUYER-001")

    # Store some preferences
    print("\n💾 Storing preferences...")
    agent.store_preference("Prefers modern architecture", "style")
    agent.store_preference("Wants home office space", "feature")
    agent.store_preference("Budget around $1 million", "budget")

    # Get recommendations
    print("\n🏠 Getting personalized recommendations...\n")
    results = agent.recommend("Show me available properties")

    for p in results:
        print(f"  📍 {p['address']}")
        print(f"     ${p['price']:,.0f} | {p['bedrooms']}bd")
        print(f"     {p['description'][:100]}...")
        print()

    # Show stored preferences
    print("📋 Stored preferences:")
    for pref in agent.get_preferences():
        print(f"  - {pref}")

    _client.close()

if __name__ == "__main__":
    main()
