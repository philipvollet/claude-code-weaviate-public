"""
Tutorial 08: Medical FAQ Bot with Naive RAG
===========================================
Safe medical Q&A with disclaimers and severity awareness.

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

EMERGENCY_KEYWORDS = [
    "chest pain", "difficulty breathing", "can't breathe", "stroke",
    "heart attack", "severe bleeding", "unconscious", "suicide",
    "overdose", "seizure", "anaphylaxis"
]

def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )

def setup_collection(client):
    if not client.collections.exists("MedicalFAQ"):
        client.collections.create(
            name="MedicalFAQ",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="faq_id", data_type=DataType.TEXT),
                Property(name="question", data_type=DataType.TEXT),
                Property(name="answer", data_type=DataType.TEXT),
                Property(name="category", data_type=DataType.TEXT),
                Property(name="severity", data_type=DataType.TEXT),
                Property(name="disclaimer", data_type=DataType.TEXT),
            ]
        )

def load_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    faqs = client.collections.get("MedicalFAQ")
    if faqs.aggregate.over_all(total_count=True).total_count == 0:
        with faqs.batch.dynamic() as batch:
            for faq in data["medical_faqs"]:
                batch.add_object(properties=faq)

class MedicalResponse(dspy.Signature):
    """Answer medical questions with appropriate caution and disclaimers."""
    context: str = dspy.InputField(desc="Medical FAQ content")
    question: str = dspy.InputField(desc="User's health question")

    answer: str = dspy.OutputField(desc="Clear, educational answer")
    severity: str = dspy.OutputField(desc="low/moderate/high/critical")
    seek_care: str = dspy.OutputField(desc="yes/no - should they see a doctor?")

class MedicalFAQBot:
    def __init__(self, model="claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")

    def check_emergency(self, query: str) -> bool:
        return any(kw in query.lower() for kw in EMERGENCY_KEYWORDS)

    def ask(self, question: str) -> dict:
        # Emergency check
        if self.check_emergency(question):
            return {
                "answer": "⚠️ EMERGENCY: Based on your description, please seek immediate medical attention. Call 911 or go to the nearest emergency room.",
                "severity": "critical",
                "seek_care": "yes",
                "disclaimer": "This is a potential medical emergency. Do not delay seeking professional help.",
                "is_emergency": True
            }

        # Retrieve relevant FAQs
        faqs = _client.collections.get("MedicalFAQ")
        results = faqs.query.hybrid(query=question, limit=3)

        if not results.objects:
            return {
                "answer": "I don't have specific information about that. Please consult a healthcare provider.",
                "severity": "unknown",
                "seek_care": "yes",
                "disclaimer": "Always consult a healthcare professional for medical advice.",
                "is_emergency": False
            }

        # Build context
        context_parts = []
        max_severity = "low"
        severity_order = {"low": 0, "moderate": 1, "high": 2, "critical": 3}

        for obj in results.objects:
            p = obj.properties
            context_parts.append(f"Q: {p['question']}\nA: {p['answer']}")
            if severity_order.get(p.get('severity', 'low'), 0) > severity_order.get(max_severity, 0):
                max_severity = p.get('severity', 'low')

        context = "\n\n---\n\n".join(context_parts)

        # Generate response
        rag = dspy.ChainOfThought(MedicalResponse)
        result = rag(context=context, question=question, lm=self.model)

        # Build disclaimer based on severity
        if result.severity in ['critical', 'high']:
            disclaimer = "⚠️ This information suggests you should consult a healthcare professional promptly."
        elif result.seek_care.lower() == 'yes':
            disclaimer = "Consider discussing this with your healthcare provider for personalized advice."
        else:
            disclaimer = "This information is for educational purposes only and not a substitute for professional medical advice."

        return {
            "answer": result.answer,
            "severity": result.severity,
            "seek_care": result.seek_care,
            "disclaimer": disclaimer,
            "is_emergency": False
        }

def main():
    global _client

    print("=" * 60)
    print("Tutorial 08: Medical FAQ Bot")
    print("⚠️  For educational purposes only - not medical advice")
    print("=" * 60)

    _client = get_client()
    setup_collection(_client)
    load_data(_client)

    bot = MedicalFAQBot()

    questions = [
        "How much water should I drink daily?",
        "What are the symptoms of diabetes?",
        "What are the warning signs of a stroke?",
        "How can I lower my cholesterol naturally?",
    ]

    for q in questions:
        print(f"\n❓ {q}")
        result = bot.ask(q)

        severity_emoji = {"low": "🟢", "moderate": "🟡", "high": "🟠", "critical": "🔴"}
        print(f"\n💬 {result['answer'][:400]}...")
        print(f"\n{severity_emoji.get(result['severity'], '⚪')} Severity: {result['severity'].upper()}")
        print(f"🏥 Seek care: {result['seek_care']}")
        print(f"\n📋 {result['disclaimer']}")
        print("-" * 60)

    # Interactive
    print("\n💬 Ask a health question (type 'quit' to exit)")
    while True:
        try:
            q = input("\n❓ You: ").strip()
            if q.lower() in ['quit', 'exit', 'q']:
                break
            result = bot.ask(q)
            print(f"\n💬 {result['answer']}")
            print(f"\n📋 {result['disclaimer']}")
        except KeyboardInterrupt:
            break

    _client.close()

if __name__ == "__main__":
    main()
