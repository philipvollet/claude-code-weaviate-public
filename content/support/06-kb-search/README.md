# Tutorial 06: Knowledge Base Search with Naive RAG

> Build a support knowledge base search that answers customer questions

## What You'll Learn
- Applying Naive RAG to support documentation
- Hybrid search for technical content
- Formatting knowledge base results for users
- Adding confidence scoring

## Prerequisites
- Weaviate Cloud account
- Python 3.9+

## Use Case

Customer support teams need quick access to solutions. This tutorial builds a RAG system that:
1. Searches knowledge base articles
2. Generates helpful answers
3. Provides source attribution

## Implementation

### Knowledge Base Schema

```python
client.collections.create(
    name="KnowledgeBase",
    vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
    properties=[
        Property(name="article_id", data_type=DataType.TEXT),
        Property(name="title", data_type=DataType.TEXT),
        Property(name="content", data_type=DataType.TEXT),
        Property(name="category", data_type=DataType.TEXT),
        Property(name="tags", data_type=DataType.TEXT_ARRAY),
    ]
)
```

### RAG Agent

```python
class KBSearchAgent:
    def __init__(self, client, model="claude-sonnet-4-5"):
        self.client = client
        self.model = dspy.LM(f"anthropic/{model}")

    def search(self, question: str) -> dict:
        # Retrieve articles
        kb = self.client.collections.get("KnowledgeBase")
        results = kb.query.hybrid(query=question, limit=3)

        # Format context
        context = "\n\n".join([
            f"Article: {obj.properties['title']}\n{obj.properties['content']}"
            for obj in results.objects
        ])

        # Generate answer
        rag = dspy.ChainOfThought(KBResponse)
        result = rag(context=context, question=question, lm=self.model)

        return {
            "answer": result.answer,
            "sources": [obj.properties['title'] for obj in results.objects]
        }
```

### Example Usage

```python
agent = KBSearchAgent(client)

response = agent.search("How do I enable two-factor authentication?")
print(response["answer"])
print(f"Sources: {response['sources']}")
```

## Key Points

1. **Hybrid search** works well for technical documentation
2. **Source attribution** builds trust with users
3. **Category filtering** can narrow results when needed

---

*Full implementation in [implementation.py](./implementation.py)*
