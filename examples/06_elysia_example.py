"""
Pattern 6: Elysia Framework
===========================
Using the Elysia agentic framework for decision tree-based orchestration.

Elysia provides:
- Decision tree-based tool selection
- Built-in Weaviate query tools
- Async tool execution
- Automatic error handling

Run: python examples/06_elysia_example.py

Note: Requires elysia-ai package: pip install elysia-ai
"""

# =============================================================================
# WEAVIATE CLOUD CONNECTION
# =============================================================================
# 1. Sign up at https://console.weaviate.cloud/ (free tier available)
# 2. Create a cluster and copy your credentials
# 3. Create .env file with WEAVIATE_URL and WEAVIATE_API_KEY

import os
import sys
import asyncio

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType

def get_weaviate_client():
    """Connect to Weaviate Cloud."""
    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )
    return client

# Verify connection
print("Connecting to Weaviate Cloud...")
client = get_weaviate_client()
print(f"Connected: {client.is_ready()}")
client.close()

# =============================================================================
# SAMPLE DATA SETUP
# =============================================================================

def setup_sample_data():
    """Create sample collection for Elysia demo."""
    client = get_weaviate_client()

    if client.collections.exists("KnowledgeBase"):
        print("KnowledgeBase collection already exists")
        client.close()
        return

    client.collections.create(
        name="KnowledgeBase",
        vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
        properties=[
            Property(name="title", data_type=DataType.TEXT),
            Property(name="content", data_type=DataType.TEXT),
            Property(name="topic", data_type=DataType.TEXT),
        ]
    )

    collection = client.collections.get("KnowledgeBase")

    articles = [
        {"title": "Getting Started with Weaviate", "content": "Weaviate is an open-source vector database. You can install it via Docker or use Weaviate Cloud for a managed solution.", "topic": "setup"},
        {"title": "Vector Search Basics", "content": "Vector search finds similar items by comparing their numerical representations (embeddings). Weaviate uses HNSW algorithm for fast approximate nearest neighbor search.", "topic": "concepts"},
        {"title": "Hybrid Search Guide", "content": "Hybrid search combines vector similarity with keyword matching (BM25). Use alpha parameter to balance between the two: alpha=1 is pure vector, alpha=0 is pure keyword.", "topic": "search"},
        {"title": "Schema Design Tips", "content": "Design your schema around your query patterns. Use appropriate data types and consider which properties need to be searchable vs filterable.", "topic": "best-practices"},
        {"title": "Python Client Tutorial", "content": "The Weaviate Python client v4 uses a fluent API. Connect with weaviate.connect_to_weaviate_cloud() and use collection.query for searches.", "topic": "tutorials"},
    ]

    for article in articles:
        collection.data.insert(article)

    print(f"Created KnowledgeBase collection with {len(articles)} articles")
    client.close()

# =============================================================================
# ELYSIA IMPLEMENTATION
# =============================================================================

def run_elysia_demo():
    """
    Demonstrate the Elysia framework.

    Elysia uses decision trees to orchestrate tool calls.
    Tools are defined with the @elysia.tool decorator.
    """
    try:
        import elysia
        from elysia.tools.text import FakeTextResponse
    except ImportError:
        print("\nError: Elysia not installed")
        print("Install with: pip install elysia-ai")
        return

    # Check for API key
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("\nWarning: ANTHROPIC_API_KEY not set")
        print("Elysia works best with Anthropic models")
        return

    # Configure Elysia
    print("\nConfiguring Elysia...")
    elysia.configure(
        base_model="claude-sonnet-4-5",
        base_provider="anthropic",
        logging_level="ERROR"
    )

    # Create decision tree
    print("Creating decision tree...")
    tree = elysia.Tree("demo", use_elysia_collections=False)

    # Add text response tool (allows the tree to terminate)
    tree.add_tool(FakeTextResponse)

    # Define custom Weaviate search tool
    @elysia.tool
    async def search_knowledge_base(query: str, limit: int = 3):
        """
        Search the knowledge base for relevant articles.

        Args:
            query: Search query in natural language
            limit: Maximum number of results to return
        """
        client = get_weaviate_client()

        if not client.collections.exists("KnowledgeBase"):
            client.close()
            return {"error": "KnowledgeBase collection not found"}

        collection = client.collections.get("KnowledgeBase")
        response = collection.query.hybrid(query=query, limit=limit)

        results = [
            {
                "title": obj.properties.get("title"),
                "content": obj.properties.get("content"),
                "topic": obj.properties.get("topic"),
            }
            for obj in response.objects
        ]

        client.close()
        return results

    @elysia.tool
    async def get_article_by_topic(topic: str):
        """
        Get articles by topic category.

        Args:
            topic: Topic to filter by (e.g., 'setup', 'concepts', 'tutorials')
        """
        client = get_weaviate_client()

        if not client.collections.exists("KnowledgeBase"):
            client.close()
            return {"error": "Collection not found"}

        collection = client.collections.get("KnowledgeBase")

        from weaviate.classes.query import Filter
        response = collection.query.fetch_objects(
            filters=Filter.by_property("topic").equal(topic),
            limit=10
        )

        results = [
            {"title": obj.properties.get("title"), "topic": obj.properties.get("topic")}
            for obj in response.objects
        ]

        client.close()
        return results

    # Add tools to tree
    tree.add_tool(search_knowledge_base)
    tree.add_tool(get_article_by_topic)

    # Run queries
    queries = [
        "How do I get started with Weaviate?",
        "Explain how hybrid search works",
        "What tutorials are available?",
    ]

    for query in queries:
        print(f"\n{'─' * 60}")
        print(f"Query: {query}")
        print("─" * 60)

        # Elysia's tree is callable
        response, metadata = tree(query)

        print(f"\nResponse: {response}")

# =============================================================================
# ALTERNATIVE: Manual Implementation
# =============================================================================

def manual_elysia_alternative():
    """
    If Elysia is not available, here's a simple decision tree pattern.
    """
    print("\n" + "=" * 60)
    print("MANUAL ALTERNATIVE (if Elysia unavailable)")
    print("=" * 60)

    def search_kb(query: str):
        """Manual search implementation."""
        client = get_weaviate_client()

        if not client.collections.exists("KnowledgeBase"):
            client.close()
            return []

        collection = client.collections.get("KnowledgeBase")
        response = collection.query.hybrid(query=query, limit=3)

        results = [obj.properties for obj in response.objects]
        client.close()
        return results

    # Simple decision tree
    def process_query(query: str):
        query_lower = query.lower()

        # Route based on keywords (simple heuristic)
        if "tutorial" in query_lower or "guide" in query_lower:
            results = search_kb("tutorial guide")
        elif "how" in query_lower:
            results = search_kb(query)
        else:
            results = search_kb(query)

        return results

    query = "How do I search with Weaviate?"
    print(f"\nQuery: {query}")
    results = process_query(query)
    print(f"Results: {results}")

# =============================================================================
# MAIN EXAMPLE
# =============================================================================

def main():
    print("\n" + "=" * 60)
    print("PATTERN 6: ELYSIA FRAMEWORK")
    print("=" * 60)

    # Setup sample data
    print("\nSetting up sample data...")
    setup_sample_data()

    # Try Elysia
    print("\n" + "=" * 60)
    print("USING ELYSIA FRAMEWORK")
    print("=" * 60)

    run_elysia_demo()

    # Show manual alternative
    manual_elysia_alternative()


if __name__ == "__main__":
    main()
