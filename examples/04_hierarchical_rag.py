"""
Pattern 4: Hierarchical RAG
===========================
Advanced RAG with a nested agent that constructs sophisticated queries with filters.

The outer Router Agent decides what to search, while the inner Query Agent
builds the actual search query with filters based on the schema.

Run: python examples/04_hierarchical_rag.py
"""

# =============================================================================
# WEAVIATE CLOUD CONNECTION
# =============================================================================
# 1. Sign up at https://console.weaviate.cloud/ (free tier available)
# 2. Create a cluster and copy your credentials
# 3. Create .env file with WEAVIATE_URL and WEAVIATE_API_KEY

import os
import sys
from typing import Any, Dict, List, Literal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.query import Filter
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
# LLM SETUP
# =============================================================================

import dspy
from pydantic import BaseModel, Field

def get_llm_model() -> str:
    """Get available LLM model."""
    if os.getenv("ANTHROPIC_API_KEY"):
        return "claude-sonnet-4-5"
    elif os.getenv("OPENAI_API_KEY"):
        return "gpt-4o"
    elif os.getenv("GEMINI_API_KEY"):
        return "gemini-2.0-flash"
    raise ValueError("No LLM API key found")

# =============================================================================
# SAMPLE DATA SETUP
# =============================================================================

def setup_communications_data():
    """Create Communications collection with sample support tickets."""
    client = get_weaviate_client()

    if client.collections.exists("Communications"):
        print("Communications collection already exists")
        client.close()
        return

    # Create collection with filterable properties
    client.collections.create(
        name="Communications",
        vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
        properties=[
            Property(name="content", data_type=DataType.TEXT),
            Property(name="author", data_type=DataType.TEXT),
            Property(name="sender_type", data_type=DataType.TEXT),  # "agent" or "customer"
            Property(name="category", data_type=DataType.TEXT),
            Property(name="priority", data_type=DataType.TEXT),
        ]
    )

    collection = client.collections.get("Communications")

    # Sample support communications
    sample_data = [
        {"content": "I can't log into my account. I've tried resetting my password twice.", "author": "John Customer", "sender_type": "customer", "category": "authentication", "priority": "high"},
        {"content": "I've reset your password and sent a new link to your email.", "author": "Sarah Agent", "sender_type": "agent", "category": "authentication", "priority": "high"},
        {"content": "My payment was declined but the money was taken from my account.", "author": "Emily Customer", "sender_type": "customer", "category": "billing", "priority": "high"},
        {"content": "I see the charge is pending. It will be refunded within 3-5 business days.", "author": "Mike Agent", "sender_type": "agent", "category": "billing", "priority": "high"},
        {"content": "How do I change my subscription plan?", "author": "Tom Customer", "sender_type": "customer", "category": "subscription", "priority": "medium"},
        {"content": "You can change your plan in Settings > Subscription > Change Plan.", "author": "Lisa Agent", "sender_type": "agent", "category": "subscription", "priority": "medium"},
        {"content": "The app crashes when I try to upload files larger than 10MB.", "author": "Alice Customer", "sender_type": "customer", "category": "technical", "priority": "high"},
        {"content": "This is a known issue. Our team is working on a fix for the next release.", "author": "Dev Agent", "sender_type": "agent", "category": "technical", "priority": "high"},
        {"content": "Great service! The new feature works perfectly.", "author": "Happy Customer", "sender_type": "customer", "category": "feedback", "priority": "low"},
        {"content": "Thank you for your positive feedback! We're glad you're enjoying the feature.", "author": "Support Agent", "sender_type": "agent", "category": "feedback", "priority": "low"},
    ]

    for item in sample_data:
        collection.data.insert(item)

    print(f"Created Communications collection with {len(sample_data)} items")
    client.close()

# =============================================================================
# QUERY CONSTRUCTION MODELS
# =============================================================================

class SearchFilter(BaseModel):
    """A single filter condition."""
    field: str = Field(description="The field to filter on")
    operator: Literal["=", "!=", ">", "<"] = Field(description="Comparison operator")
    value: Any = Field(description="Value to compare against")


class Search(BaseModel):
    """Complete search specification."""
    query: str = Field(description="Semantic search query")
    filters: List[SearchFilter] = Field(description="Filters to apply")
    limit: int = Field(default=5, description="Number of results to return")


class SearchCreation(dspy.Signature):
    """Query agent that constructs search from natural language."""
    user_prompt: str = dspy.InputField()
    schema: str = dspy.InputField(description="Available fields and their types")

    search: Search = dspy.OutputField(
        description="Constructed search query with filters"
    )

# =============================================================================
# HIERARCHICAL RAG AGENT
# =============================================================================

def format_filters(search_filters: List[SearchFilter]):
    """Convert SearchFilter list to Weaviate Filter objects."""
    if not search_filters:
        return None

    filters = []
    for sf in search_filters:
        prop_filter = Filter.by_property(sf.field)
        if sf.operator == "=":
            filters.append(prop_filter.equal(sf.value))
        elif sf.operator == "!=":
            filters.append(prop_filter.not_equal(sf.value))
        elif sf.operator == ">":
            filters.append(prop_filter.greater_than(sf.value))
        elif sf.operator == "<":
            filters.append(prop_filter.less_than(sf.value))

    return Filter.all_of(filters) if len(filters) > 1 else filters[0] if filters else None


def query_agent(collection_name: str, user_prompt: str) -> str:
    """
    Hierarchical query agent that constructs and executes searches.

    This agent:
    1. Reads the collection schema
    2. Uses an LLM to construct a search with appropriate filters
    3. Executes the search on Weaviate
    4. Returns results
    """
    client = get_weaviate_client()

    if not client.collections.exists(collection_name):
        client.close()
        return f"Collection '{collection_name}' not found"

    collection = client.collections.get(collection_name)

    # Get schema for the LLM
    config = collection.config.get()
    schema = "\n".join([
        f"- {p.name}: {p.data_type}"
        for p in config.properties
    ])

    # Construct search using LLM
    query_builder = dspy.ChainOfThought(SearchCreation)
    model = dspy.LM(get_llm_model())

    result = query_builder(
        user_prompt=user_prompt,
        schema=schema,
        lm=model,
    )

    search = result.search
    print(f"  Constructed Query: {search.query}")
    print(f"  Filters: {search.filters}")
    print(f"  Limit: {search.limit}")

    # Execute search
    weaviate_filter = format_filters(search.filters)

    if weaviate_filter:
        response = collection.query.hybrid(
            query=search.query,
            filters=weaviate_filter,
            limit=search.limit
        )
    else:
        response = collection.query.hybrid(
            query=search.query,
            limit=search.limit
        )

    results = [obj.properties for obj in response.objects]
    client.close()

    return str(results) if results else "No results found"


# =============================================================================
# ROUTER AGENT WITH HIERARCHICAL RAG
# =============================================================================

class AgentResponse(dspy.Signature):
    """Router agent response."""
    user_prompt: str = dspy.InputField()
    available_tools: str = dspy.InputField()

    response: str = dspy.OutputField()
    tool: str | None = dspy.OutputField()
    tool_inputs: Dict[str, Any] | None = dspy.OutputField()


class HierarchicalRAGAgent:
    """
    Agent that uses hierarchical query construction for complex searches.
    """

    def __init__(self, model: str):
        self.model = dspy.LM(model)
        self.router = dspy.ChainOfThought(AgentResponse)

    def search(self, user_request: str) -> str:
        """
        Process a search request with intelligent query construction.
        """
        # For this example, we directly use the query agent
        # In production, you'd have the router decide which collection to search

        print(f"\nConstructing query for: {user_request}")
        print("-" * 40)

        results = query_agent("Communications", user_request)

        return results

# =============================================================================
# MAIN EXAMPLE
# =============================================================================

def main():
    print("\n" + "=" * 60)
    print("PATTERN 4: HIERARCHICAL RAG")
    print("=" * 60)

    # Setup sample data
    print("\nSetting up sample data...")
    setup_communications_data()

    model = get_llm_model()
    print(f"\nUsing model: {model}")

    agent = HierarchicalRAGAgent(model=model)

    # Example queries with implied filters
    queries = [
        "Find high priority billing issues from customers",
        "Show me agent responses about technical problems",
        "What authentication issues have been reported?",
    ]

    for query in queries:
        print(f"\n{'═' * 60}")
        print(f"User Request: {query}")
        print("═" * 60)

        results = agent.search(query)

        print(f"\nResults:")
        print(results[:500] + "..." if len(results) > 500 else results)


if __name__ == "__main__":
    main()
