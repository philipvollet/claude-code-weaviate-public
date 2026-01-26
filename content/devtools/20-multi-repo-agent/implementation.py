"""
Tutorial 20: Multi-Repo Knowledge Agent
======================================
Search across multiple project documentations.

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

def search_all_repos(query: str) -> str:
    """Search across all repository documentation."""
    docs = _client.collections.get("Documentation")
    results = docs.query.hybrid(query=query, limit=5)

    by_repo = {}
    for obj in results.objects:
        repo = obj.properties.get("repo", "unknown")
        if repo not in by_repo:
            by_repo[repo] = []
        by_repo[repo].append(obj.properties)

    output = []
    for repo, items in by_repo.items():
        output.append(f"📦 **{repo}**")
        for item in items:
            output.append(f"   - {item['title']}")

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
        output.append(f"📄 {p['title']}\n   {p['content'][:150]}...")

    return "\n\n".join(output) if output else f"No docs found in {repo}"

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
        # Search all repos
        search_results = search_all_repos(query)

        # Generate answer
        responder = dspy.ChainOfThought(MultiRepoResponse)
        result = responder(query=query, context=search_results, lm=self.model)

        return {
            "answer": result.answer,
            "sources": result.sources,
            "search_results": search_results
        }

def main():
    global _client

    print("=" * 60)
    print("Tutorial 20: Multi-Repo Knowledge Agent")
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
        print(f"\n🔍 {q}\n")
        result = agent.ask(q)
        print(f"💬 {result['answer'][:400]}...")
        print(f"\n📚 Sources: {result['sources']}")
        print("-" * 60)

    _client.close()

if __name__ == "__main__":
    main()
