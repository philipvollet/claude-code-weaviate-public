# Build a Legal Case Search System with Naive RAG

> Create a legal research assistant that finds relevant case precedents and synthesizes answers with proper citations.

**Pattern:** Naive RAG | **Difficulty:** Beginner | **Time:** 30 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate RAG Guide](https://weaviate.io/developers/weaviate/starter-guides/generative) | Official guide to Retrieval Augmented Generation |
| [Hybrid Search for Documents](https://weaviate.io/developers/weaviate/search/hybrid) | Combining semantic and keyword search |
| [Filtering in Weaviate](https://weaviate.io/developers/weaviate/search/filters) | Filter by jurisdiction, date, and more |
| [Vector Search Use Cases](https://weaviate.io/blog/vector-search-use-cases) | Real-world applications including legal |

---

## What You'll Learn

- How to apply Naive RAG to legal document search
- Finding relevant case precedents using semantic search
- Filtering by jurisdiction and case type
- Generating answers with proper legal citations
- Structuring legal response outputs with DSPy

---

## Prerequisites

- Python 3.10+
- [Weaviate Cloud account](https://console.weaviate.cloud/) (free tier works)
- Anthropic API key (or OpenAI/Google alternative)
- Basic understanding of RAG patterns

---

## The Problem

Legal professionals spend hours searching for relevant precedents. Traditional keyword search fails because:

- "Wrongful termination" should find "unfair dismissal" cases
- "Breach of contract" relates to "contractual violation"
- Context matters: employment law vs. commercial law

You need a system that:
1. Understands the semantic meaning of legal queries
2. Retrieves relevant cases across different phrasings
3. Synthesizes answers with proper case citations
4. Filters by jurisdiction and case type when needed

---

## Architecture

```mermaid
flowchart TD
    A[Legal Query] --> B[Hybrid Search]
    B --> C[LegalDocs Collection]
    C --> D[Retrieved Cases]
    D --> E[Build Context]
    E --> F[DSPy LegalResponse]
    F --> G{Generate}
    G --> H[Analysis]
    G --> I[Citations]
    H --> J[Formatted Response]
    I --> J
```

The Naive RAG pattern retrieves relevant cases via hybrid search, then uses an LLM to synthesize a response with proper citations.

---

## Step-by-Step Implementation

### Step 1: Set Up Your Environment

```bash
pip install weaviate-client dspy-ai python-dotenv
```

Create a `.env` file:

```bash
WEAVIATE_URL=https://your-cluster.weaviate.network
WEAVIATE_API_KEY=your-weaviate-key
ANTHROPIC_API_KEY=your-anthropic-key
```

### Step 2: Create the Legal Documents Collection

```python
import os
import json
import dspy
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from dotenv import load_dotenv

load_dotenv()

def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )

def setup_collection(client):
    if not client.collections.exists("LegalDocs"):
        client.collections.create(
            name="LegalDocs",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="doc_id", data_type=DataType.TEXT),
                Property(name="title", data_type=DataType.TEXT),
                Property(name="content", data_type=DataType.TEXT),
                Property(name="case_type", data_type=DataType.TEXT),
                Property(name="jurisdiction", data_type=DataType.TEXT),
                Property(name="year", data_type=DataType.INT),
                Property(name="outcome", data_type=DataType.TEXT),
            ]
        )
```

**Key point:** The schema includes `jurisdiction`, `year`, and `case_type` for filtering. The `outcome` field helps assess precedent relevance.

### Step 3: Load Legal Documents

```python
def load_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    docs = client.collections.get("LegalDocs")
    if docs.aggregate.over_all(total_count=True).total_count == 0:
        with docs.batch.dynamic() as batch:
            for doc in data["legal_documents"]:
                # Exclude nested fields not in schema
                doc_data = {k: v for k, v in doc.items() if k != "key_issues"}
                batch.add_object(properties=doc_data)
        print(f"Loaded {len(data['legal_documents'])} legal documents")
```

### Step 4: Create the Legal Response Signature

```python
class LegalResponse(dspy.Signature):
    """Answer legal research questions based on case documents."""
    context: str = dspy.InputField(desc="Relevant legal documents")
    question: str = dspy.InputField(desc="Legal research question")
    answer: str = dspy.OutputField(desc="Analysis with case citations")
    relevant_cases: str = dspy.OutputField(desc="List of cited cases")
```

**Key point:** The signature requires both an analysis and explicit case citations. This ensures the LLM properly attributes its reasoning.

### Step 5: Build the Legal Search Agent

```python
class LegalSearchAgent:
    def __init__(self, client, model="claude-sonnet-4-5"):
        self.client = client
        self.model = dspy.LM(f"anthropic/{model}")

    def search(self, query: str, limit: int = 3) -> dict:
        docs = self.client.collections.get("LegalDocs")
        results = docs.query.hybrid(query=query, limit=limit)

        if not results.objects:
            return {"answer": "No relevant cases found.", "cases": []}

        # Build context with case metadata
        context_parts = []
        for obj in results.objects:
            p = obj.properties
            context_parts.append(
                f"**{p['title']}** ({p['jurisdiction']}, {p['year']})\n"
                f"Type: {p['case_type']} | Outcome: {p['outcome']}\n"
                f"{p['content']}"
            )

        context = "\n\n---\n\n".join(context_parts)

        # Generate response with citations
        rag = dspy.ChainOfThought(LegalResponse)
        result = rag(context=context, question=query, lm=self.model)

        return {
            "answer": result.answer,
            "cases": [obj.properties['title'] for obj in results.objects],
            "relevant_cases": result.relevant_cases
        }
```

### Step 6: Run the Agent

```python
def main():
    print("=" * 60)
    print("Legal Case Search")
    print("=" * 60)

    client = get_client()
    setup_collection(client)
    load_data(client)

    agent = LegalSearchAgent(client)

    queries = [
        "employment discrimination cases with favorable outcomes",
        "software licensing agreement terms",
        "medical malpractice precedents",
    ]

    for q in queries:
        print(f"\nQuery: {q}")
        result = agent.search(q)
        print(f"\nAnswer: {result['answer'][:400]}...")
        print(f"\nCases cited: {', '.join(result['cases'])}")
        print("-" * 60)

    client.close()

if __name__ == "__main__":
    main()
```

---

## Example Output

```
Query: employment discrimination cases with favorable outcomes

Answer: Based on the retrieved cases, employment discrimination claims have
seen favorable outcomes when plaintiffs can demonstrate a clear pattern of
discriminatory behavior and document their complaints through proper HR
channels.

In Smith v. TechCorp (California, 2022), the plaintiff successfully argued
wrongful termination based on age discrimination, resulting in reinstatement
and back pay. The court emphasized the importance of documenting performance
reviews that contradicted the employer's stated reasons for termination.

Johnson v. RetailCo (New York, 2021) established that statistical evidence
of hiring patterns can support systemic discrimination claims...

Cases cited: Smith v. TechCorp, Johnson v. RetailCo, Williams v. MegaBank

------------------------------------------------------------

Query: software licensing agreement terms

Answer: Software licensing agreements typically include several key provisions
that courts examine when disputes arise.

In DataSoft v. Enterprise Solutions (Delaware, 2023), the court upheld a
limitation of liability clause that capped damages at the license fee paid.
However, the court noted that such clauses must be conspicuous and mutually
agreed upon.

Key terms commonly litigated include:
- Scope of use restrictions
- Intellectual property ownership
- Automatic renewal provisions
- Limitation of liability...

Cases cited: DataSoft v. Enterprise Solutions, CloudTech License Dispute
```

---

## Common Issues

**Problem:** Search returns irrelevant cases
- **Solution:** Ensure your legal documents have detailed `content` fields. Hybrid search needs rich text to find semantic matches.

**Problem:** Citations not properly formatted
- **Solution:** Modify the DSPy signature to be more specific about citation format requirements.

**Problem:** Jurisdiction filtering not working
- **Solution:** Use Weaviate filters: `Filter.by_property("jurisdiction").equal("California")`

---

## Extending This Example

1. **Add jurisdiction filtering** - Let users specify state or federal court
2. **Citation network** - Track which cases cite each other
3. **Time-bound search** - Filter by case year for recent precedents
4. **Multi-document synthesis** - Compare holdings across similar cases

---

## Conclusion

You've built a legal case search system that demonstrates:

- **Naive RAG** retrieves relevant cases via hybrid search
- **Structured outputs** ensure proper citations in responses
- **Rich metadata** (jurisdiction, year, outcome) enables filtering
- **Semantic search** finds cases across different legal phrasings

**Important:** This tutorial is for educational purposes. Production legal research systems require verification by legal professionals.

**Next:** [Tutorial 13 - Contract Analysis Pipeline](../13-contract-analysis/) to learn sequential agents for multi-step document review.

---

## Resources

- [Full implementation code](./implementation.py)
- [Weaviate Hybrid Search Docs](https://weaviate.io/developers/weaviate/search/hybrid)
- [DSPy Documentation](https://dspy.ai/)
