"""
Tutorial 13: Contract Analysis Pipeline
======================================
Sequential agent for contract review.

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

def setup_and_load(client):
    if not client.collections.exists("LegalDocs"):
        client.collections.create(
            name="LegalDocs",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="title", data_type=DataType.TEXT),
                Property(name="content", data_type=DataType.TEXT),
                Property(name="case_type", data_type=DataType.TEXT),
            ]
        )
        with open("../data.json") as f:
            data = json.load(f)
        docs = client.collections.get("LegalDocs")
        with docs.batch.dynamic() as batch:
            for doc in data["legal_documents"]:
                batch.add_object(properties={k: v for k, v in doc.items() if k not in ["key_issues", "doc_id", "jurisdiction", "year", "outcome"]})

class ClauseExtraction(dspy.Signature):
    """Extract key clauses from contract text."""
    contract: str = dspy.InputField()
    clauses: str = dspy.OutputField(desc="Key clauses identified")
    risks: str = dspy.OutputField(desc="Potential risk areas")

class ContractAnalyzer:
    def __init__(self, model="claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")

    def find_similar(self, contract_type: str) -> str:
        docs = _client.collections.get("LegalDocs")
        results = docs.query.hybrid(query=contract_type, limit=2)
        return "\n".join([f"- {o.properties['title']}" for o in results.objects])

    def analyze(self, contract_text: str) -> dict:
        print("  Step 1: Finding similar contracts...")
        similar = self.find_similar(contract_text[:100])

        print("  Step 2: Extracting clauses...")
        extractor = dspy.ChainOfThought(ClauseExtraction)
        result = extractor(contract=contract_text[:2000], lm=self.model)

        return {
            "similar_contracts": similar,
            "clauses": result.clauses,
            "risks": result.risks
        }

def main():
    global _client

    print("=" * 60)
    print("Tutorial 13: Contract Analysis Pipeline")
    print("=" * 60)

    _client = get_client()
    setup_and_load(_client)

    analyzer = ContractAnalyzer()

    sample_contract = """
    SOFTWARE LICENSE AGREEMENT
    This agreement grants the Licensee a non-exclusive license to use the Software.
    Limitation of Liability: In no event shall Licensor be liable for any indirect damages.
    Term: This agreement is effective for 12 months with automatic renewal.
    """

    print(f"\n📄 Analyzing contract...\n")
    result = analyzer.analyze(sample_contract)

    print(f"📚 Similar contracts: {result['similar_contracts']}")
    print(f"\n📋 Key clauses:\n{result['clauses']}")
    print(f"\n⚠️  Risks:\n{result['risks']}")

    _client.close()

if __name__ == "__main__":
    main()
