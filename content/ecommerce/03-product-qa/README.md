# Tutorial 03: Product Q&A Assistant

> Build a simple RAG system that answers questions about products using Weaviate

## What You'll Learn
- How Naive RAG (Retrieval Augmented Generation) works
- Using Weaviate as a retrieval backend
- Combining search results with LLM generation
- When simple RAG is (and isn't) the right choice

## Prerequisites
- Weaviate Cloud account
- Python 3.9+
- Anthropic API key

## The Pattern: Naive RAG

Naive RAG is the simplest retrieval-augmented generation pattern. It retrieves relevant documents and passes them to an LLM to generate an answer.

```
User Question → Search Weaviate → Get Top K Results → LLM Generates Answer
```

**When to use Naive RAG:**
- Simple Q&A over a document corpus
- Questions that can be answered with retrieved context
- When you don't need complex filtering or multi-step reasoning

**Limitations:**
- No filtering by metadata (use Hierarchical RAG for that)
- Single retrieval step (can miss relevant info)
- May struggle with complex queries requiring reasoning

## Architecture

```mermaid
flowchart LR
    A[User Question] --> B[Hybrid Search]
    B --> C[Top 5 Products]
    C --> D[Format Context]
    D --> E[LLM + Question]
    E --> F[Generated Answer]
```

## Implementation

### Step 1: Connect and Setup

```python
import weaviate
from weaviate.classes.init import Auth
import dspy
import os

client = weaviate.connect_to_weaviate_cloud(
    cluster_url=os.getenv("WEAVIATE_URL"),
    auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
)
```

### Step 2: Define Retrieval Function

```python
def retrieve_products(query: str, limit: int = 5) -> list[dict]:
    """
    Retrieve relevant products using hybrid search.
    Returns list of product dictionaries.
    """
    products = client.collections.get("Products")

    response = products.query.hybrid(
        query=query,
        limit=limit,
        return_metadata=["score"]  # Optional: see relevance scores
    )

    results = []
    for obj in response.objects:
        results.append(obj.properties)

    return results
```

### Step 3: Define RAG Signature

```python
class RAGResponse(dspy.Signature):
    """Answer questions about products using the provided context."""

    context: str = dspy.InputField(desc="Retrieved product information")
    question: str = dspy.InputField(desc="User's question")

    answer: str = dspy.OutputField(desc="Helpful answer based on the context")
```

### Step 4: Build the RAG Agent

```python
class NaiveRAGAgent:
    def __init__(self, model: str = "claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")

    def _format_context(self, products: list[dict]) -> str:
        """Format products into readable context."""
        context_parts = []
        for i, p in enumerate(products, 1):
            context_parts.append(
                f"Product {i}: {p['name']}\n"
                f"  Brand: {p['brand']}\n"
                f"  Price: ${p['price']}\n"
                f"  Rating: {p['rating']}/5\n"
                f"  Description: {p['description']}\n"
                f"  In Stock: {'Yes' if p['in_stock'] else 'No'}"
            )
        return "\n\n".join(context_parts)

    def ask(self, question: str) -> str:
        """Answer a question using RAG."""

        # 1. Retrieve relevant products
        products = retrieve_products(question, limit=5)

        if not products:
            return "I couldn't find any relevant products to answer your question."

        # 2. Format context
        context = self._format_context(products)

        # 3. Generate answer
        rag = dspy.ChainOfThought(RAGResponse)
        result = rag(
            context=context,
            question=question,
            lm=self.model
        )

        return result.answer
```

### Step 5: Test the Agent

```python
agent = NaiveRAGAgent()

questions = [
    "What's the best option for noise-cancelling headphones?",
    "Which products are good for a home office?",
    "What's the difference between the air purifier and the coffee machine?",
    "Do you have any products for fitness tracking?",
]

for q in questions:
    print(f"Q: {q}")
    print(f"A: {agent.ask(q)}\n")
```

## Example Output

```
Q: What's the best option for noise-cancelling headphones?

A: Based on the products available, the ProSound Wireless Headphones X500
is your best option for noise-cancelling headphones. At $249.99, it offers:

- Active noise cancellation
- 40-hour battery life
- Hi-Res audio support
- Memory foam ear cushions
- 4.7/5 rating from 1,823 reviews

It's currently in stock and highly rated by customers for both
comfort and audio quality.
```

## Customization Points

### Retrieval Strategy

**Hybrid Search** (recommended for most cases):
```python
response = products.query.hybrid(query=query, limit=5, alpha=0.5)
```

**Pure Vector Search** (for semantic similarity):
```python
response = products.query.near_text(query=query, limit=5)
```

**Keyword Search** (for exact matches):
```python
response = products.query.bm25(query=query, limit=5)
```

### Context Window Management

For large result sets, truncate or summarize:
```python
def _format_context(self, products: list[dict], max_chars: int = 4000) -> str:
    context = ""
    for p in products:
        entry = f"{p['name']}: {p['description'][:200]}...\n"
        if len(context) + len(entry) > max_chars:
            break
        context += entry
    return context
```

### Adding Source Attribution

```python
class RAGResponseWithSources(dspy.Signature):
    context: str = dspy.InputField()
    question: str = dspy.InputField()

    answer: str = dspy.OutputField()
    sources: str = dspy.OutputField(desc="Product names used in the answer")
```

## When to Upgrade to Hierarchical RAG

Use **Hierarchical RAG** (Tutorial 04) when you need:
- Filtering by price, category, brand, etc.
- Complex queries like "headphones under $200 with good ratings"
- Multi-step retrieval with different search strategies

## Key Takeaways

1. **Naive RAG is simple but effective** for basic Q&A
2. **Hybrid search** balances semantic and keyword matching
3. **Context formatting** affects answer quality
4. **Know the limitations** and upgrade patterns when needed

## Resources

- [Weaviate Hybrid Search](https://weaviate.io/developers/weaviate/search/hybrid)
- [RAG Best Practices](https://weaviate.io/developers/weaviate/starter-guides/generative)

---

*Next: [Advanced Product Filtering](../04-smart-filters/) with Hierarchical RAG*
