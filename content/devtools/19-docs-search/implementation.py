"""
Tutorial 19: Documentation Search Agent
======================================
Search developer documentation with Router Agent.

Run: python implementation.py
"""

import os
import json
import dspy
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from weaviate.classes.query import Filter
from dotenv import load_dotenv

load_dotenv()

_client = None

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

def load_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    docs = client.collections.get("Documentation")
    if docs.aggregate.over_all(total_count=True).total_count == 0:
        with docs.batch.dynamic() as batch:
            for doc in data["documentation"]:
                doc_data = {k: v for k, v in doc.items() if k != "tags"}
                batch.add_object(properties=doc_data)

# Tools
def search_docs(query: str, limit: int = 3) -> str:
    """Search all documentation by topic or concept."""
    docs = _client.collections.get("Documentation")
    results = docs.query.hybrid(query=query, limit=int(limit))
    output = []
    for obj in results.objects:
        p = obj.properties
        output.append(f"📄 **{p['title']}** [{p['doc_type']}]\n   {p['content'][:150]}...")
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
        output.append(f"💻 {p['title']}\n{p['content'][:200]}...")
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
        return f"📚 **{p['title']}**\n\n{p['content']}"
    return "API reference not found"

def search_by_language(language: str, topic: str = "") -> str:
    """Search documentation filtered by programming language."""
    docs = _client.collections.get("Documentation")
    results = docs.query.hybrid(
        query=topic or language,
        filters=Filter.by_property("language").equal(language),
        limit=5
    )
    output = [f"📄 {obj.properties['title']}" for obj in results.objects]
    return "\n".join(output) if output else f"No {language} documentation found"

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
        tools_desc = "\n".join([f"- {n}: {f.__doc__}" for n, f in self.tools.items()])

        agent = dspy.ChainOfThought(DocsResponse)
        result = agent(query=query, tools=tools_desc, lm=self.model)

        if result.tool and result.tool != "none" and result.tool in self.tools:
            tool_result = self.tools[result.tool](result.tool_input)
            return f"{result.response}\n\n{tool_result}"
        return result.response

def main():
    global _client

    print("=" * 60)
    print("Tutorial 19: Documentation Search Agent")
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
        print(f"\n🔍 {q}\n")
        response = agent.search(q)
        print(response)
        print("-" * 60)

    _client.close()

if __name__ == "__main__":
    main()
