"""
Tutorial 12: Legal Case Search with Naive RAG
=============================================
Search legal documents and find precedents.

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

_client = None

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

def load_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    docs = client.collections.get("LegalDocs")
    if docs.aggregate.over_all(total_count=True).total_count == 0:
        with docs.batch.dynamic() as batch:
            for doc in data["legal_documents"]:
                doc_data = {k: v for k, v in doc.items() if k != "key_issues"}
                batch.add_object(properties=doc_data)

class LegalResponse(dspy.Signature):
    """Answer legal research questions based on case documents."""
    context: str = dspy.InputField(desc="Relevant legal documents")
    question: str = dspy.InputField(desc="Legal research question")
    answer: str = dspy.OutputField(desc="Analysis with case citations")
    relevant_cases: str = dspy.OutputField(desc="List of cited cases")

class LegalSearchAgent:
    def __init__(self, model="claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")

    def search(self, query: str, limit: int = 3) -> dict:
        docs = _client.collections.get("LegalDocs")
        results = docs.query.hybrid(query=query, limit=limit)

        if not results.objects:
            return {"answer": "No relevant cases found.", "cases": []}

        context = "\n\n---\n\n".join([
            f"**{o.properties['title']}** ({o.properties['jurisdiction']}, {o.properties['year']})\n"
            f"Type: {o.properties['case_type']} | Outcome: {o.properties['outcome']}\n"
            f"{o.properties['content']}"
            for o in results.objects
        ])

        rag = dspy.ChainOfThought(LegalResponse)
        result = rag(context=context, question=query, lm=self.model)

        return {
            "answer": result.answer,
            "cases": [o.properties['title'] for o in results.objects],
            "relevant_cases": result.relevant_cases
        }

def main():
    global _client

    print("=" * 60)
    print("Tutorial 12: Legal Case Search")
    print("=" * 60)

    _client = get_client()
    setup_collection(_client)
    load_data(_client)

    agent = LegalSearchAgent()

    queries = [
        "employment discrimination cases with favorable outcomes",
        "software licensing agreement terms",
        "medical malpractice precedents",
    ]

    for q in queries:
        print(f"\n⚖️  Query: {q}")
        result = agent.search(q)
        print(f"\n📜 Answer: {result['answer'][:400]}...")
        print(f"\n📚 Cases: {', '.join(result['cases'])}")
        print("-" * 60)

    _client.close()

if __name__ == "__main__":
    main()
