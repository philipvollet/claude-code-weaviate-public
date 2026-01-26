# Build a Product Q&A Assistant with Naive RAG

> Create a simple but effective retrieval-augmented generation system that answers questions about your product catalog.

**Pattern:** Naive RAG | **Difficulty:** Beginner | **Time:** 25 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate RAG Guide](https://weaviate.io/developers/weaviate/starter-guides/generative) | Official guide to Retrieval Augmented Generation |
| [Hybrid Search Explained](https://weaviate.io/blog/hybrid-search-explained) | Understanding hybrid search for better retrieval |
| [Generative Search](https://weaviate.io/developers/weaviate/search/generative) | RAG with Weaviate's generative module |
| [DSPy Documentation](https://dspy.ai/) | Structured LLM outputs |

---

## What You'll Learn

- The fundamentals of Retrieval-Augmented Generation (RAG)
- Using hybrid search for better retrieval
- Formatting context for optimal LLM responses
- Adding source attribution to answers

---

## Prerequisites

- Python 3.10+
- Weaviate Cloud account
- Anthropic API key
- Basic understanding of vector search

---

## The Problem

Users ask natural language questions about your products:

- *"What's the best option for noise-cancelling headphones?"*
- *"Which products would you recommend for a home office?"*
- *"Compare the air purifier and the coffee machine."*

You can't pre-program answers for every possible question. Instead, you need a system that:
1. **Retrieves** relevant product information
2. **Generates** accurate answers based on that information

This is RAG - Retrieval-Augmented Generation.

---

## Architecture

```mermaid
flowchart LR
    A[User Question] --> B[Hybrid Search]
    B --> C[Retrieve Top 5 Products]
    C --> D[Format as Context]
    D --> E[LLM + Context + Question]
    E --> F[Generated Answer]

    style B fill:#4169E1
    style E fill:#FF6347
```

**Naive RAG** is the simplest RAG pattern - one retrieval, one generation. No filters, no iteration.

---

## Step-by-Step Implementation

### Step 1: Set Up Retrieval Function

The retrieval function uses hybrid search to find relevant products:

```python
import weaviate
from weaviate.classes.init import Auth

_client = None

def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )

def retrieve_products(query: str, limit: int = 5) -> list[dict]:
    """
    Retrieve relevant products using hybrid search.
    Combines semantic (vector) and keyword (BM25) search.
    """
    products = _client.collections.get("Products")

    response = products.query.hybrid(
        query=query,
        limit=limit,
        alpha=0.5  # Balance: 0=keyword only, 1=vector only, 0.5=balanced
    )

    return [obj.properties for obj in response.objects]
```

**Key point:** `alpha=0.5` balances semantic understanding with exact keyword matching. Adjust based on your use case.

### Step 2: Format Context for the LLM

Raw database results need formatting for the LLM to use effectively:

```python
def format_context(products: list[dict]) -> str:
    """Format retrieved products into readable context."""
    if not products:
        return "No products found."

    context_parts = []
    for i, p in enumerate(products, 1):
        stock_status = "In Stock" if p.get('in_stock') else "Out of Stock"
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
```

**Key point:** Include all fields that might be relevant for answering questions. Structure clearly so the LLM can parse it.

### Step 3: Define RAG Signatures

```python
import dspy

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
    sources: str = dspy.OutputField(desc="Product names referenced")
    confidence: str = dspy.OutputField(desc="High/Medium/Low based on context relevance")
```

The second signature adds **transparency** - users can see which products informed the answer.

### Step 4: Build the RAG Agent

```python
class NaiveRAGAgent:
    """Simple RAG agent for product Q&A."""

    def __init__(self, model: str = "claude-sonnet-4-5", with_sources: bool = False):
        self.model = dspy.LM(f"anthropic/{model}")
        self.with_sources = with_sources

    def ask(self, question: str, num_results: int = 5) -> dict:
        """Answer a question using RAG."""

        # Step 1: Retrieve
        products = retrieve_products(question, limit=num_results)

        if not products:
            return {
                "answer": "I couldn't find any relevant products.",
                "sources": [],
                "confidence": "Low"
            }

        # Step 2: Format context
        context = format_context(products)

        # Step 3: Generate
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
```

### Step 5: Test Your Q&A System

```python
def main():
    global _client

    _client = get_client()
    # Setup collection and load data...

    agent = NaiveRAGAgent(with_sources=True)

    questions = [
        "What's the best option for noise-cancelling headphones?",
        "Which products would you recommend for a home office?",
        "I need something for my kitchen under $200.",
    ]

    for question in questions:
        print(f"\nQuestion: {question}")

        result = agent.ask(question)

        print(f"Answer: {result['answer']}")
        print(f"Sources: {result['sources']}")
        print(f"Confidence: {result['confidence']}")

    _client.close()
```

---

## Example Output

```
Question: What's the best option for noise-cancelling headphones?

Answer: Based on the available products, I recommend the **ProSound Wireless X500**
at $249.99. It features premium noise cancellation technology, 40-hour battery
life, and has an excellent 4.7/5 rating from over 3,400 reviews. It's currently
in stock and ready to ship.

If you're looking for a more budget-friendly option, the BeatMax Pro at $179.99
also offers good noise cancellation with a 4.5/5 rating.

Sources: ProSound Wireless X500, BeatMax Pro Headphones
Confidence: High
```

---

## Understanding Hybrid Search

Hybrid search combines two approaches:

| Approach | Good For | Example |
|----------|----------|---------|
| **Keyword (BM25)** | Exact matches, product names | "ProSound X500" |
| **Semantic (Vector)** | Conceptual similarity | "something to block noise" |
| **Hybrid** | Best of both | "noise-cancelling headphones under $300" |

The `alpha` parameter controls the balance:
- `alpha=0.0` - Pure keyword search
- `alpha=0.5` - Balanced (recommended default)
- `alpha=1.0` - Pure semantic search

---

## Common Issues

**Problem:** Irrelevant products in results
- **Solution:** Adjust `alpha` parameter. If users use specific terms, lower alpha. For conceptual queries, raise it.

**Problem:** Answer doesn't use the context
- **Solution:** Check your signature's docstring. Make it clear the LLM should only use provided context.

**Problem:** "No products found" for valid queries
- **Solution:** Verify data is loaded and check your search query format.

---

## Extending This Example

1. **Add filtering** - Pre-filter by category before RAG (see Tutorial 04)
2. **Multi-turn conversation** - Remember previous questions
3. **Confidence thresholds** - Return "I don't know" for low confidence
4. **Re-ranking** - Use a second model to re-rank retrieved products

---

## Naive RAG Limitations

This pattern works well for simple Q&A but struggles with:

- **Complex filters** - "Electronics under $100 with 4+ stars"
- **Comparisons requiring multiple retrievals**
- **Questions about data not in the index**

For these cases, see [Tutorial 04 - Hierarchical RAG](../04-smart-filters/).

---

## Conclusion

Naive RAG is the foundation of more complex patterns. Key takeaways:

- **Retrieve → Format → Generate** - The basic RAG flow
- **Hybrid search** - Combines keyword and semantic matching
- **Context formatting** - Structure matters for LLM comprehension
- **Source attribution** - Builds user trust

**Next:** [Tutorial 04 - Smart Filters](../04-smart-filters/) to learn Hierarchical RAG with automatic filter extraction.

---

## Resources

- [Full implementation code](./implementation.py)
- [Weaviate Hybrid Search](https://weaviate.io/developers/weaviate/search/hybrid)
- [RAG Best Practices](https://weaviate.io/blog/rag-evaluation)
