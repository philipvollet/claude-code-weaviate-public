# Build a Documentation Search Agent with Router Pattern

> Create a developer documentation assistant that intelligently searches across docs, code examples, and API references.

**Pattern:** Router Agent | **Difficulty:** Beginner | **Time:** 30 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate Hybrid Search](https://weaviate.io/developers/weaviate/search/hybrid) | Combining semantic and keyword search |
| [Filtering by Type](https://weaviate.io/developers/weaviate/search/filters) | Filtering docs by category |
| [Building AI Agents](https://weaviate.io/blog/ai-agents) | Agent architecture patterns |
| [DSPy Tool Selection](https://dspy.ai/) | Structured LLM outputs for routing |

---

## What You'll Learn

- How to build Router Agents for developer documentation
- Creating specialized tools for different doc types
- Filtering by documentation category (tutorials, API, guides)
- Combining search with language-specific filtering
- Using DSPy for intelligent tool selection

---

## Prerequisites

- Python 3.10+
- [Weaviate Cloud account](https://console.weaviate.cloud/) (free tier works)
- Anthropic API key (or OpenAI/Google alternative)
- Basic understanding of vector search

---

## The Problem

Developer documentation comes in different forms:

- **Tutorials**: Step-by-step guides with code examples
- **API References**: Technical specifications and parameters
- **Conceptual Guides**: Explanations of how things work
- **Code Examples**: Runnable snippets for specific tasks

A simple search can't distinguish between "show me an example" and "what are the API parameters". You need a Router Agent that selects the right tool based on developer intent.

---

## Architecture

```mermaid
flowchart LR
    A[Developer Query] --> B[Router Agent]
    B --> C{Analyze Intent}
    C -->|General| D[search_docs]
    C -->|Examples| E[find_examples]
    C -->|API| F[get_api_reference]
    C -->|Language| G[search_by_language]
    D --> H[Documentation Collection]
    E --> H
    F --> H
    G --> H
    H --> I[Filtered Results]
```

The Router Agent analyzes each query and selects the most appropriate search tool.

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

def setup_collection(client):
    if not client.collections.exists("Documentation"):
        client.collections.create(
            name="Documentation",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="doc_id", data_type=DataType.TEXT),
                Property(name="title", data_type=DataType.TEXT),
                Property(name="content", data_type=DataType.TEXT),
                Property(name="language", data_type=DataType.TEXT),
                Property(name="doc_type", data_type=DataType.TEXT),
                Property(name="repo", data_type=DataType.TEXT),
            ]
        )
```

**Key point:** The `doc_type` and `language` properties enable filtered searches for specific documentation categories.

### Step 3: Define Four Specialized Tools

```python
_client = None  # Global reference

def search_docs(query: str, limit: int = 3) -> str:
    """Search all documentation by topic or concept."""
    docs = _client.collections.get("Documentation")
    results = docs.query.hybrid(query=query, limit=int(limit))
    output = []
    for obj in results.objects:
        p = obj.properties
        output.append(
            f"**{p['title']}** [{p['doc_type']}]\n"
            f"  {p['content'][:150]}..."
        )
    return "\n\n".join(output) if output else "No documentation found"

def find_examples(topic: str) -> str:
    """Find code examples for a specific topic."""
    docs = _client.collections.get("Documentation")
    results = docs.query.hybrid(
        query=topic,
        filters=Filter.by_property("doc_type").equal("Tutorial"),
        limit=3
    )
    output = []
    for obj in results.objects:
        p = obj.properties
        output.append(f"{p['title']}\n{p['content'][:200]}...")
    return "\n\n".join(output) if output else "No examples found"

def get_api_reference(api_name: str) -> str:
    """Get API reference documentation."""
    docs = _client.collections.get("Documentation")
    results = docs.query.hybrid(
        query=api_name,
        filters=Filter.by_property("doc_type").equal("API Reference"),
        limit=1
    )
    if results.objects:
        p = results.objects[0].properties
        return f"**{p['title']}**\n\n{p['content']}"
    return "API reference not found"

def search_by_language(language: str, topic: str = "") -> str:
    """Search documentation filtered by programming language."""
    docs = _client.collections.get("Documentation")
    results = docs.query.hybrid(
        query=topic or language,
        filters=Filter.by_property("language").equal(language),
        limit=5
    )
    output = [f"  {obj.properties['title']}" for obj in results.objects]
    return "\n".join(output) if output else f"No {language} documentation found"
```

**Key point:** Each tool uses different filters to retrieve the most relevant documentation type.

### Step 4: Build the Router Agent

```python
class DocsResponse(dspy.Signature):
    """Developer documentation assistant."""
    query: str = dspy.InputField()
    tools: str = dspy.InputField()
    response: str = dspy.OutputField()
    tool: str = dspy.OutputField(desc="Tool to use or 'none'")
    tool_input: str = dspy.OutputField()

class DocsSearchAgent:
    def __init__(self, model="claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")
        self.tools = {
            "search_docs": search_docs,
            "find_examples": find_examples,
            "get_api_reference": get_api_reference,
            "search_by_language": search_by_language,
        }

    def search(self, query: str) -> str:
        tools_desc = "\n".join([
            f"- {name}: {func.__doc__}"
            for name, func in self.tools.items()
        ])

        agent = dspy.ChainOfThought(DocsResponse)
        result = agent(query=query, tools=tools_desc, lm=self.model)

        if result.tool and result.tool != "none" and result.tool in self.tools:
            tool_result = self.tools[result.tool](result.tool_input)
            return f"{result.response}\n\n{tool_result}"
        return result.response
```

### Step 5: Run the Agent

```python
def main():
    global _client

    print("=" * 60)
    print("Documentation Search Agent")
    print("=" * 60)

    _client = get_client()
    setup_collection(_client)
    load_data(_client)

    agent = DocsSearchAgent()

    queries = [
        "How do I connect to Weaviate Cloud?",
        "Show me examples of hybrid search",
        "What's the API for near_text queries?",
        "Find Python documentation about filters",
    ]

    for q in queries:
        print(f"\nQuery: {q}\n")
        response = agent.search(q)
        print(response)
        print("-" * 60)

    _client.close()

if __name__ == "__main__":
    main()
```

---

## Example Output

```
Query: How do I connect to Weaviate Cloud?

I'll search the documentation for connection guides.

**Getting Started with Weaviate Cloud** [Guide]
  To connect to Weaviate Cloud, first create an account at
  console.weaviate.cloud. Then get your cluster URL and API key...

**Python Client Connection** [Tutorial]
  Use weaviate.connect_to_weaviate_cloud() with your cluster URL
  and Auth.api_key() for authentication...

------------------------------------------------------------

Query: Show me examples of hybrid search

Here are some code examples for hybrid search:

Hybrid Search Tutorial
  from weaviate.classes.query import HybridFusion

  results = collection.query.hybrid(
      query="your search text",
      fusion_type=HybridFusion.RELATIVE_SCORE,
      limit=10
  )...

------------------------------------------------------------

Query: What's the API for near_text queries?

**near_text API Reference**

The near_text operator performs semantic search using text queries.

Parameters:
- concepts (list[str]): Text to search for
- certainty (float): Minimum certainty threshold (0-1)
- distance (float): Maximum distance threshold
- move_to/move_away: Fine-tune vector direction
```

---

## Common Issues

**Problem:** Wrong tool selected for query
- **Solution:** Review tool docstrings. Make them clearly distinct about when each should be used.

**Problem:** No results for language filter
- **Solution:** Ensure documentation data includes the `language` field. Check exact match spelling.

**Problem:** API reference returns tutorials
- **Solution:** Verify `doc_type` values in your data match the filter strings exactly ("API Reference" vs "api-reference").

---

## Extending This Example

1. **Version filtering** - Add version property to show docs for specific library versions
2. **Related docs** - Find related documentation based on current search
3. **Code snippet extraction** - Parse and highlight code blocks from results
4. **Multi-language** - Search across Python, JavaScript, Go examples simultaneously

---

## Conclusion

You've built a Documentation Search Agent that demonstrates:

- **Router pattern** selects the right tool based on developer intent
- **Filtered search** retrieves specific documentation types
- **DSPy signatures** ensure consistent tool selection
- **Hybrid search** finds relevant docs across different phrasings

**Next:** [Tutorial 20 - Multi-Repo Knowledge Agent](../20-multi-repo-agent/) to learn how to search across multiple project documentations.

---

## Resources

- [Full implementation code](./implementation.py)
- [Weaviate Filter Docs](https://weaviate.io/developers/weaviate/search/filters)
- [Hybrid Search Docs](https://weaviate.io/developers/weaviate/search/hybrid)
- [DSPy Documentation](https://dspy.ai/)
