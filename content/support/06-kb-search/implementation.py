"""
Tutorial 06: Knowledge Base Search with Naive RAG
=================================================
Support knowledge base search that answers customer questions.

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

def load_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    kb = client.collections.get("KnowledgeBase")
    if kb.aggregate.over_all(total_count=True).total_count == 0:
        with kb.batch.dynamic() as batch:
            for article in data["knowledge_base"]:
                batch.add_object(properties=article)

# RAG Signature
class KBResponse(dspy.Signature):
    """Answer support questions using knowledge base articles."""
    context: str = dspy.InputField(desc="Knowledge base articles")
    question: str = dspy.InputField(desc="Customer question")
    answer: str = dspy.OutputField(desc="Helpful answer with steps if applicable")
    confidence: str = dspy.OutputField(desc="High/Medium/Low based on context match")

class KBSearchAgent:
    def __init__(self, model="claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")

    def search(self, question: str, limit: int = 3) -> dict:
        kb = _client.collections.get("KnowledgeBase")
        results = kb.query.hybrid(query=question, limit=limit)

        if not results.objects:
            return {"answer": "No relevant articles found.", "sources": [], "confidence": "Low"}

        context = "\n\n---\n\n".join([
            f"**{obj.properties['title']}**\n{obj.properties['content']}"
            for obj in results.objects
        ])

        rag = dspy.ChainOfThought(KBResponse)
        result = rag(context=context, question=question, lm=self.model)

        return {
            "answer": result.answer,
            "sources": [obj.properties['title'] for obj in results.objects],
            "confidence": result.confidence
        }

def main():
    global _client

    print("=" * 60)
    print("Tutorial 06: Knowledge Base Search")
    print("=" * 60)

    _client = get_client()
    setup_collection(_client)
    load_data(_client)

    agent = KBSearchAgent()

    questions = [
        "How do I reset my password?",
        "What are the API rate limits?",
        "How to set up SSO with Okta?",
        "Why are my emails going to spam?",
    ]

    for q in questions:
        print(f"\n❓ {q}")
        result = agent.search(q)
        print(f"💬 {result['answer'][:300]}...")
        print(f"📎 Sources: {', '.join(result['sources'])}")
        print(f"🎯 Confidence: {result['confidence']}")

    # Interactive
    print("\n" + "-" * 60)
    while True:
        try:
            q = input("\n❓ Your question: ").strip()
            if q.lower() in ['quit', 'exit', 'q']:
                break
            result = agent.search(q)
            print(f"\n💬 {result['answer']}")
        except KeyboardInterrupt:
            break

    _client.close()

if __name__ == "__main__":
    main()
