"""
Tutorial 14: Smart Property Search (Hierarchical RAG)
====================================================
Natural language property search with filters.

Run: python implementation.py
"""

import os
import json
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

def load_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    props = client.collections.get("Properties")
    if props.aggregate.over_all(total_count=True).total_count == 0:
        with props.batch.dynamic() as batch:
            for p in data["properties"]:
                prop_data = {k: v for k, v in p.items() if k not in ["features", "lot_size", "year_built", "days_on_market"]}
                batch.add_object(properties=prop_data)

class QueryParsing(dspy.Signature):
    """Parse property search query."""
    query: str = dspy.InputField()
    search_text: str = dspy.OutputField(desc="Semantic search terms")
    max_price: str = dspy.OutputField(desc="Max price or 'none'")
    min_bedrooms: str = dspy.OutputField(desc="Min bedrooms or 'none'")
    property_type: str = dspy.OutputField(desc="Type filter or 'none'")

class PropertySearchAgent:
    def __init__(self, model="claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")

    def search(self, query: str, limit: int = 5) -> list[dict]:
        # Parse query
        parser = dspy.ChainOfThought(QueryParsing)
        parsed = parser(query=query, lm=self.model)

        print(f"  Search: {parsed.search_text}")
        print(f"  Max price: {parsed.max_price}, Min beds: {parsed.min_bedrooms}")

        # Build filters
        filters = []
        if parsed.max_price != "none":
            try:
                filters.append(Filter.by_property("price").less_or_equal(float(parsed.max_price)))
            except:
                pass
        if parsed.min_bedrooms != "none":
            try:
                filters.append(Filter.by_property("bedrooms").greater_or_equal(int(parsed.min_bedrooms)))
            except:
                pass

        weaviate_filter = Filter.all_of(filters) if filters else None

        # Search
        props = _client.collections.get("Properties")
        results = props.query.hybrid(
            query=parsed.search_text,
            filters=weaviate_filter,
            limit=limit
        )

        return [obj.properties for obj in results.objects]

def main():
    global _client

    print("=" * 60)
    print("Tutorial 14: Smart Property Search")
    print("=" * 60)

    _client = get_client()
    setup_collection(_client)
    load_data(_client)

    agent = PropertySearchAgent()

    queries = [
        "Modern condo with ocean views",
        "Family home with at least 4 bedrooms under $1 million",
        "Investment property or multi-family",
    ]

    for q in queries:
        print(f"\n🏠 Query: {q}\n")
        results = agent.search(q, limit=3)

        for p in results:
            print(f"  📍 {p['address']}")
            print(f"     ${p['price']:,.0f} | {p['bedrooms']}bd/{p['bathrooms']}ba | {p.get('sqft', 'N/A')} sqft")
        print("-" * 60)

    _client.close()

if __name__ == "__main__":
    main()
