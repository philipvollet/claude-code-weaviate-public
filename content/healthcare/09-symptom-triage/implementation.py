"""
Tutorial 09: Symptom Triage Pipeline
====================================
Multi-step symptom analysis (educational purposes only).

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
    if not client.collections.exists("MedicalFAQ"):
        client.collections.create(
            name="MedicalFAQ",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="question", data_type=DataType.TEXT),
                Property(name="answer", data_type=DataType.TEXT),
                Property(name="category", data_type=DataType.TEXT),
                Property(name="severity", data_type=DataType.TEXT),
            ]
        )
        with open("../data.json") as f:
            data = json.load(f)
        faqs = client.collections.get("MedicalFAQ")
        with faqs.batch.dynamic() as batch:
            for faq in data["medical_faqs"]:
                batch.add_object(properties=faq)

# Signatures
class SymptomAnalysis(dspy.Signature):
    """Analyze symptoms described by user."""
    description: str = dspy.InputField()
    symptoms: str = dspy.OutputField(desc="List of identified symptoms")
    duration: str = dspy.OutputField(desc="How long symptoms present")
    severity_indicators: str = dspy.OutputField(desc="Any concerning indicators")

class UrgencyAssessment(dspy.Signature):
    """Assess urgency based on symptoms."""
    symptoms: str = dspy.InputField()
    severity_indicators: str = dspy.InputField()
    medical_context: str = dspy.InputField()
    urgency: str = dspy.OutputField(desc="emergency/urgent/routine/self-care")
    reasoning: str = dspy.OutputField()

class CareRecommendation(dspy.Signature):
    """Recommend appropriate care."""
    symptoms: str = dspy.InputField()
    urgency: str = dspy.InputField()
    medical_context: str = dspy.InputField()
    recommendation: str = dspy.OutputField()
    disclaimer: str = dspy.OutputField()

class SymptomTriagePipeline:
    def __init__(self, model="claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")

    def search_medical_info(self, query: str) -> str:
        faqs = _client.collections.get("MedicalFAQ")
        results = faqs.query.hybrid(query=query, limit=3)
        return "\n".join([obj.properties['answer'][:300] for obj in results.objects])

    def triage(self, description: str) -> dict:
        print("  Step 1: Analyzing symptoms...")
        analyzer = dspy.ChainOfThought(SymptomAnalysis)
        analysis = analyzer(description=description, lm=self.model)

        print("  Step 2: Searching medical context...")
        medical_context = self.search_medical_info(analysis.symptoms)

        print("  Step 3: Assessing urgency...")
        assessor = dspy.ChainOfThought(UrgencyAssessment)
        assessment = assessor(
            symptoms=analysis.symptoms,
            severity_indicators=analysis.severity_indicators,
            medical_context=medical_context,
            lm=self.model
        )

        print("  Step 4: Generating recommendation...")
        recommender = dspy.ChainOfThought(CareRecommendation)
        recommendation = recommender(
            symptoms=analysis.symptoms,
            urgency=assessment.urgency,
            medical_context=medical_context,
            lm=self.model
        )

        return {
            "symptoms": analysis.symptoms,
            "urgency": assessment.urgency,
            "reasoning": assessment.reasoning,
            "recommendation": recommendation.recommendation,
            "disclaimer": recommendation.disclaimer
        }

def main():
    global _client

    print("=" * 60)
    print("Tutorial 09: Symptom Triage Pipeline")
    print("⚠️  EDUCATIONAL DEMO ONLY - NOT MEDICAL ADVICE")
    print("=" * 60)

    _client = get_client()
    setup_and_load(_client)

    pipeline = SymptomTriagePipeline()

    cases = [
        "I've had a mild headache for two days, probably from stress",
        "Sudden severe chest pain and shortness of breath",
        "Recurring stomach issues after eating dairy for the past month",
    ]

    for case in cases:
        print(f"\n📋 Case: {case}\n")
        result = pipeline.triage(case)

        urgency_colors = {"emergency": "🔴", "urgent": "🟠", "routine": "🟡", "self-care": "🟢"}
        print(f"\n{urgency_colors.get(result['urgency'], '⚪')} Urgency: {result['urgency'].upper()}")
        print(f"📝 Symptoms: {result['symptoms']}")
        print(f"💭 Reasoning: {result['reasoning']}")
        print(f"👉 Recommendation: {result['recommendation']}")
        print(f"\n⚠️  {result['disclaimer']}")
        print("-" * 60)

    _client.close()

if __name__ == "__main__":
    main()
