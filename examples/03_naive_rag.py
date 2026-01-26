"""
Pattern 3: Naive RAG
====================
Simple Retrieval-Augmented Generation using Weaviate as the retrieval backend.

The agent uses hybrid search (vector + keyword) to find relevant documents,
then synthesizes an answer based on the retrieved content.

Run: python examples/03_naive_rag.py
"""

# =============================================================================
# WEAVIATE CLOUD CONNECTION
# =============================================================================
# 1. Sign up at https://console.weaviate.cloud/ (free tier available)
# 2. Create a cluster and copy your credentials
# 3. Create .env file with WEAVIATE_URL and WEAVIATE_API_KEY

import os
import sys
from typing import Any, Dict, List, Tuple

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
# LLM SETUP
# =============================================================================

import dspy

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

def setup_sample_data():
    """
    Create a sample Documents collection with test data.
    Run this once to populate your Weaviate cluster.
    """
    client = get_weaviate_client()

    # Delete if exists (for clean setup)
    if client.collections.exists("Documents"):
        print("Documents collection already exists")
        client.close()
        return

    # Create collection
    client.collections.create(
        name="Documents",
        vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
        properties=[
            Property(name="content", data_type=DataType.TEXT),
            Property(name="title", data_type=DataType.TEXT),
            Property(name="category", data_type=DataType.TEXT),
        ]
    )

    # Add sample documents
    collection = client.collections.get("Documents")

    sample_docs = [
        {
            "title": "API Authentication Guide",
            "content": "API authentication can be done using API keys, OAuth 2.0, or JWT tokens. API keys are simple but less secure. OAuth 2.0 is recommended for user-facing applications. JWT tokens are stateless and scalable.",
            "category": "authentication"
        },
        {
            "title": "Vector Database Basics",
            "content": "Vector databases store data as high-dimensional vectors, enabling semantic search. Unlike traditional databases that match exact keywords, vector databases find conceptually similar content. Weaviate is a popular open-source vector database.",
            "category": "databases"
        },
        {
            "title": "Building AI Agents",
            "content": "AI agents combine LLMs with tools to accomplish tasks autonomously. Key components include: a router for tool selection, memory for context, and retrieval for accessing external knowledge. Popular frameworks include LangChain, DSPy, and Elysia.",
            "category": "ai"
        },
        {
            "title": "Hybrid Search Explained",
            "content": "Hybrid search combines vector similarity search with keyword (BM25) search. This provides the best of both worlds: semantic understanding from vectors and precise matching from keywords. Weaviate supports hybrid search natively.",
            "category": "search"
        },
        {
            "title": "RAG Architecture Patterns",
            "content": "RAG (Retrieval-Augmented Generation) enhances LLM responses with external knowledge. Basic RAG retrieves and passes documents to the LLM. Advanced patterns include query rewriting, re-ranking, and multi-step retrieval.",
            "category": "ai"
        },
    ]

    for doc in sample_docs:
        collection.data.insert(doc)

    print(f"Created Documents collection with {len(sample_docs)} documents")
    client.close()

# =============================================================================
# RAG RETRIEVAL TOOL
# =============================================================================

def retrieve_documents(query: str, limit: int = 3) -> str:
    """
    Retrieve documents from Weaviate using hybrid search.

    Hybrid search combines:
    - Vector search (semantic similarity)
    - Keyword search (BM25)

    Args:
        query: Natural language search query
        limit: Maximum number of results

    Returns:
        String representation of matching documents
    """
    client = get_weaviate_client()

    if not client.collections.exists("Documents"):
        client.close()
        return "Error: Documents collection not found. Run setup_sample_data() first."

    collection = client.collections.get("Documents")

    # Hybrid search for best results
    response = collection.query.hybrid(
        query=query,
        limit=limit,
        return_metadata=["score"]
    )

    results = []
    for obj in response.objects:
        results.append({
            "title": obj.properties.get("title", ""),
            "content": obj.properties.get("content", ""),
            "category": obj.properties.get("category", ""),
        })

    client.close()

    if not results:
        return f"No documents found for query: {query}"

    return str(results)

# =============================================================================
# RAG AGENT
# =============================================================================

class RAGResponse(dspy.Signature):
    """RAG agent response structure."""
    user_question: str = dspy.InputField()
    retrieved_documents: str = dspy.InputField()

    answer: str = dspy.OutputField(
        description="Answer the question based on the retrieved documents. "
        "Cite specific information from the documents. "
        "If documents don't contain relevant info, acknowledge this."
    )


class NaiveRAGAgent:
    """
    Simple RAG agent that retrieves documents and generates answers.

    Flow:
    1. User asks a question
    2. Agent retrieves relevant documents from Weaviate
    3. LLM synthesizes answer based on documents
    """

    def __init__(self, model: str):
        self.model = dspy.LM(model)
        self.rag = dspy.ChainOfThought(RAGResponse)

    def ask(self, question: str, num_docs: int = 3) -> Tuple[str, List[dict]]:
        """
        Answer a question using RAG.

        Args:
            question: User's question
            num_docs: Number of documents to retrieve

        Returns:
            Tuple of (answer, retrieved_documents)
        """
        # Step 1: Retrieve documents
        docs_str = retrieve_documents(question, limit=num_docs)

        # Step 2: Generate answer
        result = self.rag(
            user_question=question,
            retrieved_documents=docs_str,
            lm=self.model,
        )

        return result.answer, docs_str

# =============================================================================
# MAIN EXAMPLE
# =============================================================================

def main():
    print("\n" + "=" * 60)
    print("PATTERN 3: NAIVE RAG")
    print("=" * 60)

    # Setup sample data (run once)
    print("\nSetting up sample data...")
    setup_sample_data()

    model = get_llm_model()
    print(f"\nUsing model: {model}")

    # Create RAG agent
    rag_agent = NaiveRAGAgent(model=model)

    # Example questions
    questions = [
        "What is hybrid search and how does it work?",
        "How do I authenticate with an API?",
        "What are the main components of an AI agent?",
    ]

    for question in questions:
        print(f"\n{'─' * 60}")
        print(f"Question: {question}")
        print("─" * 60)

        answer, docs = rag_agent.ask(question)

        print(f"\nRetrieved Documents:")
        print(f"  {docs[:200]}..." if len(docs) > 200 else f"  {docs}")
        print(f"\nAnswer: {answer}")


if __name__ == "__main__":
    main()
