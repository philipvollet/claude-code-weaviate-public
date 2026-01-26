"""
Tutorial 03: Product Q&A Assistant
==================================
Simple RAG system that answers questions about products.

Run: python implementation.py
"""

import os
import json
import dspy
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from dotenv import load_dotenv

load_dotenv()

# =============================================================================
# WEAVIATE CONNECTION
# =============================================================================

def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )

_client = None

# =============================================================================
# COLLECTION SETUP
# =============================================================================

def setup_collection(client):
    if client.collections.exists("Products"):
        return

    client.collections.create(
        name="Products",
        vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
        properties=[
            Property(name="product_id", data_type=DataType.TEXT),
            Property(name="name", data_type=DataType.TEXT),
            Property(name="description", data_type=DataType.TEXT),
            Property(name="price", data_type=DataType.NUMBER),
            Property(name="category", data_type=DataType.TEXT),
            Property(name="subcategory", data_type=DataType.TEXT),
            Property(name="brand", data_type=DataType.TEXT),
            Property(name="rating", data_type=DataType.NUMBER),
            Property(name="review_count", data_type=DataType.INT),
            Property(name="in_stock", data_type=DataType.BOOL),
        ]
    )

def load_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    products = client.collections.get("Products")
    if products.aggregate.over_all(total_count=True).total_count > 0:
        return

    with products.batch.dynamic() as batch:
        for product in data["products"]:
            product_data = {k: v for k, v in product.items() if k != "features"}
            batch.add_object(properties=product_data)

# =============================================================================
# RETRIEVAL
# =============================================================================

def retrieve_products(query: str, limit: int = 5) -> list[dict]:
    """
    Retrieve relevant products using hybrid search.
    Combines semantic (vector) and keyword (BM25) search.
    """
    products = _client.collections.get("Products")

    response = products.query.hybrid(
        query=query,
        limit=limit,
        alpha=0.5  # Balance between vector (1.0) and keyword (0.0)
    )

    return [obj.properties for obj in response.objects]

# =============================================================================
# RAG SIGNATURES
# =============================================================================

class RAGResponse(dspy.Signature):
    """Answer questions about products using the provided context.
    Be helpful, accurate, and cite specific products when relevant."""

    context: str = dspy.InputField(desc="Retrieved product information")
    question: str = dspy.InputField(desc="User's question about products")

    answer: str = dspy.OutputField(desc="Helpful answer based on the context")


class RAGResponseWithSources(dspy.Signature):
    """Answer questions with source attribution."""

    context: str = dspy.InputField(desc="Retrieved product information")
    question: str = dspy.InputField(desc="User's question")

    answer: str = dspy.OutputField(desc="Detailed answer")
    sources: str = dspy.OutputField(desc="List of product names referenced")
    confidence: str = dspy.OutputField(desc="High/Medium/Low based on context relevance")

# =============================================================================
# RAG AGENT
# =============================================================================

class NaiveRAGAgent:
    """Simple RAG agent for product Q&A."""

    def __init__(self, model: str = "claude-sonnet-4-5", with_sources: bool = False):
        self.model = dspy.LM(f"anthropic/{model}")
        self.with_sources = with_sources

    def _format_context(self, products: list[dict]) -> str:
        """Format retrieved products into readable context."""
        if not products:
            return "No products found."

        context_parts = []
        for i, p in enumerate(products, 1):
            stock_status = "✓ In Stock" if p.get('in_stock') else "✗ Out of Stock"
            context_parts.append(
                f"[Product {i}]\n"
                f"Name: {p['name']}\n"
                f"Brand: {p['brand']}\n"
                f"Price: ${p['price']:.2f}\n"
                f"Category: {p['category']}\n"
                f"Rating: {p['rating']}/5 ({p.get('review_count', 0):,} reviews)\n"
                f"Status: {stock_status}\n"
                f"Description: {p['description']}"
            )

        return "\n\n".join(context_parts)

    def ask(self, question: str, num_results: int = 5) -> dict:
        """
        Answer a question using RAG.

        Returns dict with 'answer' and optionally 'sources' and 'confidence'.
        """
        # 1. Retrieve relevant products
        print(f"  📚 Retrieving relevant products...")
        products = retrieve_products(question, limit=num_results)

        if not products:
            return {
                "answer": "I couldn't find any relevant products to answer your question.",
                "sources": [],
                "confidence": "Low"
            }

        # 2. Format context
        context = self._format_context(products)

        # 3. Generate answer
        print(f"  🤖 Generating answer from {len(products)} products...")

        if self.with_sources:
            rag = dspy.ChainOfThought(RAGResponseWithSources)
            result = rag(context=context, question=question, lm=self.model)
            return {
                "answer": result.answer,
                "sources": result.sources,
                "confidence": result.confidence
            }
        else:
            rag = dspy.ChainOfThought(RAGResponse)
            result = rag(context=context, question=question, lm=self.model)
            return {
                "answer": result.answer,
                "sources": [p['name'] for p in products],
                "confidence": "N/A"
            }

# =============================================================================
# MAIN
# =============================================================================

def main():
    global _client

    print("=" * 60)
    print("Tutorial 03: Product Q&A Assistant (Naive RAG)")
    print("=" * 60)

    # Connect
    print("\n1. Connecting to Weaviate...")
    _client = get_client()

    # Setup
    print("2. Setting up data...")
    setup_collection(_client)
    load_data(_client)

    # Create agents
    print("3. Creating RAG agents...")
    simple_agent = NaiveRAGAgent(with_sources=False)
    detailed_agent = NaiveRAGAgent(with_sources=True)

    # Test questions
    print("\n4. Testing Q&A...\n")
    print("-" * 60)

    questions = [
        "What's the best option for noise-cancelling headphones?",
        "Which products would you recommend for a home office setup?",
        "What fitness tracking options do you have?",
        "I need something for my kitchen under $200. What do you suggest?",
        "Compare the air purifier and the coffee machine.",
    ]

    for question in questions:
        print(f"\n❓ Question: {question}\n")

        result = detailed_agent.ask(question)

        print(f"💬 Answer: {result['answer']}")
        print(f"\n📎 Sources: {result['sources']}")
        print(f"🎯 Confidence: {result['confidence']}")
        print("\n" + "-" * 60)

    # Interactive mode
    print("\n5. Interactive Q&A (type 'quit' to exit)")

    while True:
        try:
            question = input("\n❓ Your question: ").strip()
            if question.lower() in ['quit', 'exit', 'q']:
                break
            if not question:
                continue

            result = detailed_agent.ask(question)
            print(f"\n💬 {result['answer']}")

            if result['sources']:
                print(f"\n📎 Based on: {result['sources']}")

        except KeyboardInterrupt:
            break

    _client.close()
    print("\n\nGoodbye! 👋")


if __name__ == "__main__":
    main()
