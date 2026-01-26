# Build a Self-Service Knowledge Base with RAG

> Create a support knowledge base that answers customer questions using retrieval-augmented generation.

**Pattern:** Naive RAG | **Difficulty:** Beginner | **Time:** 20 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate RAG Guide](https://weaviate.io/developers/weaviate/starter-guides/generative) | Official RAG starter guide |
| [Hybrid Search](https://weaviate.io/developers/weaviate/search/hybrid) | Combining semantic and keyword search |
| [Knowledge Base Use Cases](https://weaviate.io/blog/vector-search-use-cases) | Real-world vector search applications |
| [DSPy Signatures](https://dspy.ai/) | Structured LLM responses |

---

## What You'll Learn

- Building a customer-facing Q&A system
- Using hybrid search for knowledge retrieval
- Generating answers with confidence scores
- Creating a self-service support experience

---

## Prerequisites

- Python 3.10+
- Weaviate Cloud account
- Anthropic API key
- Understanding of basic RAG (see Tutorial 03)

---

## The Problem

Customers want instant answers:
- *"How do I reset my password?"*
- *"What are the API rate limits?"*
- *"How to set up SSO?"*

Your support team has documented everything, but customers can't find it. A RAG-powered knowledge base lets customers get instant, accurate answers 24/7.

---

## Architecture

```mermaid
flowchart LR
    A[Customer Question] --> B[Hybrid Search]
    B --> C[Top 3 KB Articles]
    C --> D[Format Context]
    D --> E[LLM Generation]
    E --> F[Answer + Sources + Confidence]

    style E fill:#FF6347
```

---

## Step-by-Step Implementation

### Step 1: Set Up Knowledge Base Collection

```python
import weaviate
from weaviate.classes.config import Configure, Property, DataType

def setup_collection(client):
    if not client.collections.exists("KnowledgeBase"):
        client.collections.create(
            name="KnowledgeBase",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="article_id", data_type=DataType.TEXT),
                Property(name="title", data_type=DataType.TEXT),
                Property(name="content", data_type=DataType.TEXT),
                Property(name="category", data_type=DataType.TEXT),
            ]
        )
```

### Step 2: Define RAG Signature

```python
import dspy

class KBResponse(dspy.Signature):
    """Answer support questions using knowledge base articles.
    Be helpful and provide step-by-step instructions when applicable."""

    context: str = dspy.InputField(desc="Knowledge base articles")
    question: str = dspy.InputField(desc="Customer question")

    answer: str = dspy.OutputField(desc="Clear, helpful answer with steps if needed")
    confidence: str = dspy.OutputField(desc="High/Medium/Low based on how well context matches")
```

**Key point:** The `confidence` field helps identify questions that need human review.

### Step 3: Build the KB Search Agent

```python
class KBSearchAgent:
    """Knowledge base Q&A agent."""

    def __init__(self, model: str = "claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")

    def search(self, question: str, limit: int = 3) -> dict:
        """Answer a question from the knowledge base."""

        # Retrieve relevant articles
        kb = _client.collections.get("KnowledgeBase")
        results = kb.query.hybrid(query=question, limit=limit)

        if not results.objects:
            return {
                "answer": "I couldn't find relevant information. Please contact support.",
                "sources": [],
                "confidence": "Low"
            }

        # Format context
        context = "\n\n---\n\n".join([
            f"**{obj.properties['title']}**\n{obj.properties['content']}"
            for obj in results.objects
        ])

        # Generate answer
        rag = dspy.ChainOfThought(KBResponse)
        result = rag(context=context, question=question, lm=self.model)

        return {
            "answer": result.answer,
            "sources": [obj.properties['title'] for obj in results.objects],
            "confidence": result.confidence
        }
```

### Step 4: Test with Common Questions

```python
def main():
    global _client

    _client = get_client()
    setup_collection(_client)
    load_data(_client)  # Load your KB articles

    agent = KBSearchAgent()

    questions = [
        "How do I reset my password?",
        "What are the API rate limits?",
        "How to set up SSO with Okta?",
        "Why are my emails going to spam?",
    ]

    for question in questions:
        print(f"\nQ: {question}")

        result = agent.search(question)

        print(f"A: {result['answer']}")
        print(f"Sources: {', '.join(result['sources'])}")
        print(f"Confidence: {result['confidence']}")

    _client.close()
```

---

## Example Output

```
Q: How do I reset my password?

A: To reset your password, follow these steps:
1. Go to the login page and click "Forgot Password"
2. Enter your email address
3. Check your inbox for the reset link (also check spam)
4. Click the link and enter a new password
5. Password must be at least 8 characters with one number

If you don't receive the email within 5 minutes, contact support.

Sources: Password Reset Guide, Account Security FAQ
Confidence: High
```

---

## Handling Confidence Levels

Use confidence to route appropriately:

```python
def handle_question(question: str) -> str:
    result = agent.search(question)

    if result['confidence'] == 'Low':
        # Route to human agent
        return (
            f"I'm not sure about this. Let me connect you with a specialist.\n\n"
            f"In the meantime, here's what I found: {result['answer']}"
        )
    elif result['confidence'] == 'Medium':
        # Answer but offer escalation
        return (
            f"{result['answer']}\n\n"
            f"Was this helpful? Click here to chat with an agent if you need more help."
        )
    else:
        # High confidence - direct answer
        return result['answer']
```

---

## Common Issues

**Problem:** Low confidence on valid questions
- **Solution:** Check if your KB articles are detailed enough. Add more content or synonyms.

**Problem:** Wrong articles retrieved
- **Solution:** Adjust the `alpha` parameter in hybrid search. Lower alpha = more keyword matching.

**Problem:** Generic answers
- **Solution:** Add more specific content to articles. Include step-by-step instructions.

---

## Best Practices for KB Content

| Do | Don't |
|----|-------|
| Write step-by-step instructions | Use vague descriptions |
| Include common variations/synonyms | Assume users know jargon |
| Keep articles focused (one topic) | Combine unrelated topics |
| Update regularly | Let content go stale |

---

## Extending This Example

1. **Category filtering** - Search within specific categories
2. **Feedback loop** - Track which answers were helpful
3. **Article suggestions** - "You might also find these helpful..."
4. **Analytics** - Most common questions, content gaps

---

## Conclusion

A RAG-powered knowledge base provides instant self-service support. Key takeaways:

- **Hybrid search** finds relevant articles even with varied phrasing
- **Confidence scores** help route uncertain queries to humans
- **Clear article structure** improves answer quality
- **Source attribution** builds user trust

**Next:** [Tutorial 07 - Context-Aware Support](../07-context-agent/) for memory-powered agents.

---

## Resources

- [Full implementation code](./implementation.py)
- [Weaviate Hybrid Search](https://weaviate.io/developers/weaviate/search/hybrid)
- [DSPy Signatures](https://dspy.ai/)
