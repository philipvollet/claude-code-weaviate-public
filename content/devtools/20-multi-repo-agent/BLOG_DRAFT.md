# Build a Multi-Repository Knowledge Agent with Elysia

> Create an agent that searches across multiple project documentations to provide comprehensive answers with source citations.

**Pattern:** Elysia Framework | **Difficulty:** Intermediate | **Time:** 35 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Elysia Framework](https://github.com/weaviate/elysia) | Weaviate's agent orchestration framework |
| [Weaviate Hybrid Search](https://weaviate.io/developers/weaviate/search/hybrid) | Semantic + keyword search |
| [Filtering by Repository](https://weaviate.io/developers/weaviate/search/filters) | Scoping searches to specific repos |
| [Agentic RAG Patterns](https://weaviate.io/blog/what-is-agentic-rag) | Multi-source retrieval patterns |

---

## What You'll Learn

- How to search across multiple repository documentations
- Aggregating knowledge from different sources
- Generating answers with proper source citations
- Using Elysia for cross-project knowledge retrieval
- Repository-aware result grouping

---

## Prerequisites

- Python 3.10+
- [Weaviate Cloud account](https://console.weaviate.cloud/) (free tier works)
- Anthropic API key (or OpenAI/Google alternative)
- Completed [Tutorial 19 - Docs Search](../19-docs-search/) recommended

---

## The Problem

Developers often work with multiple libraries together:

- **Weaviate** for vector database
- **DSPy** for structured LLM outputs
- **Elysia** for agent orchestration

Questions often span multiple projects:
- "How do I build a RAG agent with Weaviate and DSPy?"
- "How do hybrid search and DSPy signatures work together?"

You need an agent that searches across all documentation and synthesizes comprehensive answers with proper source attribution.

---

## Architecture

```mermaid
flowchart TD
    A[Developer Query] --> B[Multi-Repo Agent]
    B --> C[Search All Repos]
    C --> D[Documentation Collection]
    D --> E[Results Grouped by Repo]
    E --> F{Aggregate}
    F --> G[Weaviate Docs]
    F --> H[DSPy Docs]
    F --> I[Elysia Docs]
    G --> J[DSPy Response Generator]
    H --> J
    I --> J
    J --> K[Answer with Citations]
```

The agent searches across all repositories, groups results by source, and generates answers that cite the relevant documentation.

---

## Step-by-Step Implementation

### Step 1: Set Up Your Environment

```bash
pip install weaviate-client dspy-ai python-dotenv
pip install elysia  # Optional: Elysia framework
```

Create a `.env` file:

```bash
WEAVIATE_URL=https://your-cluster.weaviate.network
WEAVIATE_API_KEY=your-weaviate-key
ANTHROPIC_API_KEY=your-anthropic-key
```

### Step 2: Create the Documentation Collection

```python
import os
import json
import dspy
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from weaviate.classes.query import Filter
from dotenv import load_dotenv

load_dotenv()

def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )

def setup_and_load(client):
    if not client.collections.exists("Documentation"):
        client.collections.create(
            name="Documentation",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="title", data_type=DataType.TEXT),
                Property(name="content", data_type=DataType.TEXT),
                Property(name="repo", data_type=DataType.TEXT),
                Property(name="doc_type", data_type=DataType.TEXT),
            ]
        )

        with open("../data.json") as f:
            data = json.load(f)

        docs = client.collections.get("Documentation")
        with docs.batch.dynamic() as batch:
            for doc in data["documentation"]:
                batch.add_object(properties={
                    "title": doc["title"],
                    "content": doc["content"],
                    "repo": doc["repo"],
                    "doc_type": doc["doc_type"]
                })
```

**Key point:** The `repo` property allows filtering and grouping by source repository.

### Step 3: Create Search Functions

```python
_client = None  # Global reference

def search_all_repos(query: str) -> str:
    """Search across all repository documentation."""
    docs = _client.collections.get("Documentation")
    results = docs.query.hybrid(query=query, limit=5)

    # Group results by repository
    by_repo = {}
    for obj in results.objects:
        repo = obj.properties.get("repo", "unknown")
        if repo not in by_repo:
            by_repo[repo] = []
        by_repo[repo].append(obj.properties)

    # Format grouped results
    output = []
    for repo, items in by_repo.items():
        output.append(f"**{repo}**")
        for item in items:
            output.append(f"  - {item['title']}")

    return "\n".join(output) if output else "No documentation found"

def search_repo(repo: str, query: str) -> str:
    """Search within a specific repository."""
    docs = _client.collections.get("Documentation")
    results = docs.query.hybrid(
        query=query,
        filters=Filter.by_property("repo").equal(repo),
        limit=3
    )

    output = []
    for obj in results.objects:
        p = obj.properties
        output.append(f"{p['title']}\n  {p['content'][:150]}...")

    return "\n\n".join(output) if output else f"No docs found in {repo}"
```

**Key point:** `search_all_repos` groups results by repository for clear source attribution.

### Step 4: Build the Multi-Repo Agent

```python
class MultiRepoResponse(dspy.Signature):
    """Answer questions using documentation from multiple repositories."""
    query: str = dspy.InputField()
    context: str = dspy.InputField(desc="Search results from repos")
    answer: str = dspy.OutputField(desc="Comprehensive answer citing sources")
    sources: str = dspy.OutputField(desc="Repos and docs used")

class MultiRepoAgent:
    def __init__(self, model="claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")

    def ask(self, query: str) -> dict:
        # Search across all repositories
        search_results = search_all_repos(query)

        # Generate comprehensive answer with citations
        responder = dspy.ChainOfThought(MultiRepoResponse)
        result = responder(
            query=query,
            context=search_results,
            lm=self.model
        )

        return {
            "answer": result.answer,
            "sources": result.sources,
            "search_results": search_results
        }
```

**Key point:** The signature requires both an answer and explicit source citations.

### Step 5: Run the Agent

```python
def main():
    global _client

    print("=" * 60)
    print("Multi-Repository Knowledge Agent")
    print("=" * 60)

    _client = get_client()
    setup_and_load(_client)

    agent = MultiRepoAgent()

    queries = [
        "How do I build a RAG agent with Weaviate?",
        "What's the best way to structure LLM outputs?",
        "How do hybrid search and DSPy work together?",
    ]

    for q in queries:
        print(f"\nQuery: {q}\n")
        result = agent.ask(q)
        print(f"Answer: {result['answer'][:400]}...")
        print(f"\nSources: {result['sources']}")
        print("-" * 60)

    _client.close()

if __name__ == "__main__":
    main()
```

---

## Example Output

```
Query: How do I build a RAG agent with Weaviate?

Answer: To build a RAG (Retrieval Augmented Generation) agent with
Weaviate, you'll combine vector search with LLM generation:

1. **Store your documents** in Weaviate using the text2vec vectorizer
   to automatically generate embeddings (Weaviate docs).

2. **Search with hybrid queries** that combine semantic similarity
   with keyword matching for better retrieval (Weaviate docs).

3. **Structure your outputs** using DSPy signatures to ensure the LLM
   returns consistent, typed responses (DSPy docs).

4. **Orchestrate the flow** using Elysia's decision tree framework
   for tool selection and execution (Elysia docs).

Sources: Weaviate (Getting Started, Hybrid Search), DSPy (Signatures
Tutorial), Elysia (Basic Agent Setup)

------------------------------------------------------------

Query: How do hybrid search and DSPy work together?

Answer: Hybrid search in Weaviate retrieves relevant documents by
combining vector similarity with BM25 keyword matching. DSPy then
structures the LLM's interaction with these results:

1. Use Weaviate's `query.hybrid()` to retrieve context
2. Define a DSPy Signature with InputFields for context and question
3. Use ChainOfThought to generate responses with reasoning
4. The LLM receives structured context and returns structured output

This combination gives you both semantic understanding (hybrid search)
and reliable output formatting (DSPy signatures).

Sources: Weaviate (Hybrid Search Reference), DSPy (ChainOfThought Module)
```

---

## Common Issues

**Problem:** Results missing from some repositories
- **Solution:** Ensure all repositories have documents with the `repo` field properly set.

**Problem:** Sources not properly cited
- **Solution:** Modify the signature description to emphasize citation requirements. Add examples.

**Problem:** Irrelevant results from wrong repos
- **Solution:** Use `search_repo()` with specific repo filters when the user indicates a specific project.

---

## Extending This Example

1. **Repo prioritization** - Weight results from recently-used repositories higher
2. **Version awareness** - Filter by library version for accurate API information
3. **Cross-reference linking** - Find related docs that mention multiple projects
4. **Conversational context** - Remember which repos were discussed for follow-up questions

---

## Conclusion

You've built a Multi-Repository Knowledge Agent that demonstrates:

- **Cross-project search** finds relevant docs regardless of source
- **Result grouping** organizes findings by repository
- **Source citations** ensure answer attribution
- **DSPy signatures** structure comprehensive responses

This pattern is essential for developer tools where users work with multiple libraries together.

---

## Resources

- [Full implementation code](./implementation.py)
- [Elysia Framework](https://github.com/weaviate/elysia)
- [Weaviate Hybrid Search](https://weaviate.io/developers/weaviate/search/hybrid)
- [DSPy Documentation](https://dspy.ai/)
