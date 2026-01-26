"""
Pattern 5: Weaviate Query Agent
===============================
Using Weaviate's built-in Query Agent service for automatic query construction.

The Query Agent handles:
- Collection selection
- Filter construction
- Query execution
- Optional answer generation

This is the easiest way to add agentic RAG to your application.

Run: python examples/05_query_agent.py

Note: Requires weaviate-client[agents] package
"""

# =============================================================================
# WEAVIATE CLOUD CONNECTION
# =============================================================================
# 1. Sign up at https://console.weaviate.cloud/ (free tier available)
# 2. Create a cluster and copy your credentials
# 3. Create .env file with WEAVIATE_URL and WEAVIATE_API_KEY

import os
import sys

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
    """Create sample collection for Query Agent demo."""
    client = get_weaviate_client()

    if client.collections.exists("SupportTickets"):
        print("SupportTickets collection already exists")
        client.close()
        return

    # Create collection
    client.collections.create(
        name="SupportTickets",
        vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
        properties=[
            Property(name="title", data_type=DataType.TEXT),
            Property(name="description", data_type=DataType.TEXT),
            Property(name="status", data_type=DataType.TEXT),
            Property(name="priority", data_type=DataType.TEXT),
            Property(name="category", data_type=DataType.TEXT),
        ]
    )

    collection = client.collections.get("SupportTickets")

    tickets = [
        {"title": "Login failure", "description": "User cannot login after password reset", "status": "open", "priority": "high", "category": "auth"},
        {"title": "Payment declined", "description": "Credit card payment failing with error 402", "status": "open", "priority": "high", "category": "billing"},
        {"title": "Slow dashboard", "description": "Dashboard takes 30 seconds to load", "status": "in_progress", "priority": "medium", "category": "performance"},
        {"title": "Export not working", "description": "CSV export button does nothing when clicked", "status": "open", "priority": "medium", "category": "feature"},
        {"title": "Mobile app crash", "description": "App crashes on iOS when opening settings", "status": "resolved", "priority": "high", "category": "mobile"},
        {"title": "API rate limit", "description": "Getting 429 errors when making API calls", "status": "open", "priority": "medium", "category": "api"},
        {"title": "Invoice missing", "description": "Last month invoice not showing in billing section", "status": "resolved", "priority": "low", "category": "billing"},
        {"title": "SSO configuration", "description": "Need help setting up SAML SSO", "status": "in_progress", "priority": "medium", "category": "auth"},
    ]

    for ticket in tickets:
        collection.data.insert(ticket)

    print(f"Created SupportTickets collection with {len(tickets)} tickets")
    client.close()

# =============================================================================
# QUERY AGENT USAGE
# =============================================================================

def demo_query_agent():
    """
    Demonstrate the Weaviate Query Agent.

    The Query Agent provides two methods:
    - search(): Returns raw search results
    - ask(): Returns search results + generated answer
    """
    try:
        from weaviate.agents.query import QueryAgent
    except ImportError:
        print("\nError: Query Agent requires weaviate-client[agents]")
        print("Install with: pip install 'weaviate-client[agents]'")
        return

    client = get_weaviate_client()

    # Create Query Agent
    print("\nCreating Query Agent...")
    qa = QueryAgent(
        client=client,
        collections=["SupportTickets"]
    )

    # Example 1: Search (retrieval only)
    print("\n" + "─" * 60)
    print("Example 1: search() - Retrieval only")
    print("─" * 60)

    query1 = "Find open high priority tickets"
    print(f"Query: {query1}")

    response = qa.search(query1)

    print(f"\nConstructed search:")
    if response.searches:
        print(f"  Query: {response.searches[0].query}")
        print(f"  Filters: {response.searches[0].filters}")

    print(f"\nResults ({len(response.objects)} found):")
    for i, obj in enumerate(response.objects[:3], 1):
        print(f"  {i}. {obj.properties.get('title')} [{obj.properties.get('status')}]")

    # Example 2: Ask (retrieval + answer)
    print("\n" + "─" * 60)
    print("Example 2: ask() - Retrieval + Answer")
    print("─" * 60)

    query2 = "What billing issues are currently open?"
    print(f"Query: {query2}")

    response = qa.ask(query2)

    print(f"\nGenerated Answer:")
    print(f"  {response.final_answer}")

    # Example 3: Complex query with implied filters
    print("\n" + "─" * 60)
    print("Example 3: Complex query with implied filters")
    print("─" * 60)

    query3 = "Show me resolved authentication tickets"
    print(f"Query: {query3}")

    response = qa.search(query3)

    print(f"\nConstructed search:")
    if response.searches:
        print(f"  Query: {response.searches[0].query}")
        print(f"  Filters: {response.searches[0].filters}")

    print(f"\nResults:")
    for obj in response.objects:
        props = obj.properties
        print(f"  - {props.get('title')}: {props.get('description')[:50]}...")

    client.close()

# =============================================================================
# ALTERNATIVE: Manual Implementation
# =============================================================================

def manual_query_approach(query: str):
    """
    If Query Agent is not available, here's how to implement similar functionality.
    """
    client = get_weaviate_client()

    if not client.collections.exists("SupportTickets"):
        client.close()
        return "Collection not found"

    collection = client.collections.get("SupportTickets")

    # Simple hybrid search (no automatic filter construction)
    response = collection.query.hybrid(
        query=query,
        limit=5
    )

    results = []
    for obj in response.objects:
        results.append({
            "title": obj.properties.get("title"),
            "status": obj.properties.get("status"),
            "priority": obj.properties.get("priority"),
        })

    client.close()
    return results

# =============================================================================
# MAIN EXAMPLE
# =============================================================================

def main():
    print("\n" + "=" * 60)
    print("PATTERN 5: WEAVIATE QUERY AGENT")
    print("=" * 60)

    # Setup sample data
    print("\nSetting up sample data...")
    setup_sample_data()

    # Try Query Agent
    print("\n" + "=" * 60)
    print("USING WEAVIATE QUERY AGENT")
    print("=" * 60)

    demo_query_agent()

    # Show manual alternative
    print("\n" + "=" * 60)
    print("MANUAL ALTERNATIVE (if Query Agent unavailable)")
    print("=" * 60)

    query = "authentication issues"
    print(f"\nQuery: {query}")
    results = manual_query_approach(query)
    print(f"Results: {results}")


if __name__ == "__main__":
    main()
