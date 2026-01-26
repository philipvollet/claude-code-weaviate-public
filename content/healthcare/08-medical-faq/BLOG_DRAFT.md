# Build a Safe Medical FAQ Bot with Naive RAG

> Create a health information assistant that provides accurate answers with appropriate safety disclaimers and emergency detection.

**Pattern:** Naive RAG | **Difficulty:** Intermediate | **Time:** 35 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate RAG Guide](https://weaviate.io/developers/weaviate/starter-guides/generative) | Official guide to Retrieval Augmented Generation |
| [Hybrid Search Explained](https://weaviate.io/blog/hybrid-search-explained) | Understanding hybrid search for better retrieval |
| [Weaviate + Healthcare Use Cases](https://weaviate.io/blog) | AI applications in healthcare |
| [DSPy Signatures](https://dspy.ai/) | Structured LLM outputs documentation |

---

## What You'll Learn

- How to apply Naive RAG to sensitive healthcare content
- Implementing automatic safety disclaimers based on severity
- Building emergency keyword detection for critical situations
- Responsible AI practices for medical information systems
- Using DSPy for structured medical responses with severity levels

---

## Prerequisites

- Python 3.10+
- [Weaviate Cloud account](https://console.weaviate.cloud/) (free tier works)
- Anthropic API key (or OpenAI/Google alternative)
- Basic understanding of RAG patterns
- Familiarity with healthcare data sensitivity

---

## The Problem

Healthcare organizations need to provide patients with quick answers to common medical questions. However, medical AI systems carry unique risks:

- Providing inaccurate information could harm patients
- Missing emergency symptoms could delay critical care
- Generic responses may not convey appropriate urgency
- Legal liability requires clear disclaimers

You need a system that retrieves accurate medical information while automatically assessing severity, flagging emergencies, and always directing users to professional care when needed.

---

## Architecture

```mermaid
flowchart TD
    A[User Question] --> B{Emergency Check}
    B -->|Emergency Keywords| C[Immediate Alert]
    B -->|Normal Query| D[Vector Search]
    D --> E[Retrieve FAQs]
    E --> F[DSPy Medical Response]
    F --> G{Assess Severity}
    G -->|Critical/High| H[Urgent Disclaimer]
    G -->|Moderate| I[Consult Doctor]
    G -->|Low| J[Educational Info]
    H --> K[Response + Disclaimer]
    I --> K
    J --> K
    C --> K
```

The system first checks for emergency keywords before any processing. For normal queries, it retrieves relevant FAQs and generates a response with severity assessment and appropriate disclaimers.

---

## Step-by-Step Implementation

### Step 1: Set Up Your Environment

Create a new directory and install dependencies:

```bash
pip install weaviate-client dspy-ai python-dotenv
```

Create a `.env` file:

```bash
WEAVIATE_URL=https://your-cluster.weaviate.network
WEAVIATE_API_KEY=your-weaviate-key
ANTHROPIC_API_KEY=your-anthropic-key
```

### Step 2: Connect to Weaviate and Create the Schema

```python
import os
import json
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
```

**Key point:** The `severity` field (low/moderate/high/critical) allows the system to calibrate response urgency.

### Step 3: Define Emergency Keywords

Before any RAG processing, check for emergency situations that require immediate attention:

```python
EMERGENCY_KEYWORDS = [
    "chest pain", "difficulty breathing", "can't breathe", "stroke",
    "heart attack", "severe bleeding", "unconscious", "suicide",
    "overdose", "seizure", "anaphylaxis"
]

def check_emergency(query: str) -> bool:
    """Detect emergency keywords that require immediate action."""
    return any(kw in query.lower() for kw in EMERGENCY_KEYWORDS)
```

**Key point:** This hardcoded check ensures critical situations are never delayed by LLM processing.

### Step 4: Create the Medical Response Signature

```python
import dspy

class MedicalResponse(dspy.Signature):
    """Answer medical questions with appropriate caution and disclaimers."""
    context: str = dspy.InputField(desc="Medical FAQ content")
    question: str = dspy.InputField(desc="User's health question")

    answer: str = dspy.OutputField(desc="Clear, educational answer")
    severity: str = dspy.OutputField(desc="low/moderate/high/critical")
    seek_care: str = dspy.OutputField(desc="yes/no - should they see a doctor?")
```

**Key point:** The signature forces the LLM to always assess severity and provide care-seeking guidance.

### Step 5: Build the Medical FAQ Bot

```python
class MedicalFAQBot:
    def __init__(self, client, model="claude-sonnet-4-5"):
        self.client = client
        self.model = dspy.LM(f"anthropic/{model}")

    def ask(self, question: str) -> dict:
        # Emergency check FIRST
        if check_emergency(question):
            return {
                "answer": "EMERGENCY: Based on your description, please seek "
                         "immediate medical attention. Call 911 or go to the "
                         "nearest emergency room.",
                "severity": "critical",
                "seek_care": "yes",
                "disclaimer": "This is a potential medical emergency. "
                             "Do not delay seeking professional help.",
                "is_emergency": True
            }

        # Retrieve relevant FAQs
        faqs = self.client.collections.get("MedicalFAQ")
        results = faqs.query.hybrid(query=question, limit=3)

        if not results.objects:
            return {
                "answer": "I don't have specific information about that. "
                         "Please consult a healthcare provider.",
                "severity": "unknown",
                "seek_care": "yes",
                "disclaimer": "Always consult a healthcare professional.",
                "is_emergency": False
            }

        # Build context from retrieved FAQs
        context_parts = []
        for obj in results.objects:
            p = obj.properties
            context_parts.append(f"Q: {p['question']}\nA: {p['answer']}")

        context = "\n\n---\n\n".join(context_parts)

        # Generate response with severity assessment
        rag = dspy.ChainOfThought(MedicalResponse)
        result = rag(context=context, question=question, lm=self.model)

        # Build disclaimer based on severity
        if result.severity in ['critical', 'high']:
            disclaimer = "This information suggests you should consult a "
                        "healthcare professional promptly."
        elif result.seek_care.lower() == 'yes':
            disclaimer = "Consider discussing this with your healthcare "
                        "provider for personalized advice."
        else:
            disclaimer = "This information is for educational purposes only "
                        "and not a substitute for professional medical advice."

        return {
            "answer": result.answer,
            "severity": result.severity,
            "seek_care": result.seek_care,
            "disclaimer": disclaimer,
            "is_emergency": False
        }
```

### Step 6: Load Medical FAQ Data

```python
def load_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    faqs = client.collections.get("MedicalFAQ")
    if faqs.aggregate.over_all(total_count=True).total_count == 0:
        with faqs.batch.dynamic() as batch:
            for faq in data["medical_faqs"]:
                batch.add_object(properties=faq)
        print(f"Loaded {len(data['medical_faqs'])} medical FAQs")
```

### Step 7: Run the Bot

```python
def main():
    print("=" * 60)
    print("Medical FAQ Bot")
    print("For educational purposes only - not medical advice")
    print("=" * 60)

    client = get_client()
    setup_collection(client)
    load_data(client)

    bot = MedicalFAQBot(client)

    questions = [
        "How much water should I drink daily?",
        "What are the symptoms of diabetes?",
        "What are the warning signs of a stroke?",
        "How can I lower my cholesterol naturally?",
    ]

    severity_emoji = {
        "low": "green", "moderate": "yellow",
        "high": "orange", "critical": "red"
    }

    for q in questions:
        print(f"\nQuestion: {q}")
        result = bot.ask(q)
        print(f"Answer: {result['answer'][:300]}...")
        print(f"Severity: {result['severity'].upper()}")
        print(f"Seek care: {result['seek_care']}")
        print(f"Disclaimer: {result['disclaimer']}")
        print("-" * 60)

    client.close()

if __name__ == "__main__":
    main()
```

---

## Example Output

```
Question: How much water should I drink daily?

Answer: The general recommendation is about 8 glasses (64 ounces) of water
daily, but individual needs vary based on activity level, climate, and
health conditions. Listen to your body's thirst signals.

Severity: LOW
Seek care: no
Disclaimer: This information is for educational purposes only and not a
substitute for professional medical advice.

------------------------------------------------------------

Question: What are the warning signs of a stroke?

Answer: The warning signs of a stroke can be remembered with FAST:
- Face drooping on one side
- Arm weakness or numbness
- Speech difficulty or confusion
- Time to call 911 immediately

Other signs include sudden severe headache, vision problems, and
difficulty walking.

Severity: CRITICAL
Seek care: yes
Disclaimer: This information suggests you should consult a healthcare
professional promptly.
```

---

## Common Issues

**Problem:** Emergency keywords not detected
- **Solution:** Check that the query is being lowercased. Add more keywords to `EMERGENCY_KEYWORDS` as needed.

**Problem:** Severity always returns "low"
- **Solution:** Ensure your medical FAQ data includes the `severity` field. The LLM uses retrieved context to assess severity.

**Problem:** Responses lack appropriate caution
- **Solution:** Modify the DSPy signature description to emphasize safety. Add more explicit disclaimer logic.

---

## Extending This Example

1. **Multi-language support** - Add translation layer for non-English queries
2. **Symptom checker integration** - Connect to structured symptom databases
3. **Provider finder** - Suggest nearby healthcare providers based on severity
4. **Audit logging** - Log all queries and responses for compliance review

---

## Conclusion

You've built a medical FAQ bot that demonstrates responsible AI in healthcare:

- **Emergency detection** catches critical situations immediately
- **Severity assessment** calibrates response urgency
- **Automatic disclaimers** ensure appropriate caution
- **Hybrid search** finds semantically relevant FAQ content

**Important:** This tutorial is for educational purposes. Production healthcare systems require extensive testing, regulatory compliance, and professional medical oversight.

**Next:** [Tutorial 09 - Symptom Triage Agent](../09-symptom-triage/) to learn sequential agent patterns for multi-step medical assessment.

---

## Resources

- [Full implementation code](./implementation.py)
- [Weaviate Hybrid Search Docs](https://weaviate.io/developers/weaviate/search/hybrid)
- [DSPy Documentation](https://dspy.ai/)
- [Responsible AI in Healthcare](https://www.who.int/publications/i/item/9789240029200)
