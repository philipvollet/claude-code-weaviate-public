# Build a Symptom Triage Pipeline with Sequential Agents

> Create a multi-step medical assessment system that analyzes symptoms, evaluates urgency, and recommends appropriate care levels.

**Pattern:** Sequential Agent | **Difficulty:** Intermediate | **Time:** 40 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate Agentic RAG](https://weaviate.io/blog/what-is-agentic-rag) | Understanding agentic patterns in RAG systems |
| [Building AI Agents](https://weaviate.io/blog/ai-agents) | Comprehensive guide to AI agent architectures |
| [Hybrid Search Deep Dive](https://weaviate.io/developers/weaviate/search/hybrid) | Technical documentation on hybrid search |
| [DSPy ChainOfThought](https://dspy.ai/) | Multi-step reasoning with DSPy |

---

## What You'll Learn

- How to build Sequential Agents that chain multiple processing steps
- Creating multi-step symptom assessment workflows
- Implementing urgency classification (emergency/urgent/routine/self-care)
- Safe routing to appropriate care levels
- Using DSPy signatures for structured medical reasoning

---

## Prerequisites

- Python 3.10+
- [Weaviate Cloud account](https://console.weaviate.cloud/) (free tier works)
- Anthropic API key (or OpenAI/Google alternative)
- Completed [Tutorial 08 - Medical FAQ Bot](../08-medical-faq/) recommended
- Understanding of RAG basics

---

## The Problem

When users describe health symptoms, they often provide unstructured information. A single-step AI response can miss important details or fail to properly assess severity. Consider:

- "I've had a headache for two days" - Probably routine
- "Sudden severe chest pain and difficulty breathing" - Emergency
- "Recurring stomach issues after eating" - Needs investigation

You need a pipeline that:
1. Extracts and structures symptom information
2. Retrieves relevant medical context
3. Assesses urgency based on multiple factors
4. Provides appropriate care recommendations

---

## Architecture

```mermaid
flowchart TD
    A[User Description] --> B[Step 1: Symptom Analysis]
    B --> C[Extract Symptoms]
    B --> D[Identify Duration]
    B --> E[Note Severity Indicators]
    C --> F[Step 2: Context Retrieval]
    D --> F
    E --> F
    F --> G[Vector Search Medical FAQs]
    G --> H[Step 3: Urgency Assessment]
    H --> I{Classify Urgency}
    I -->|Emergency| J[Call 911]
    I -->|Urgent| K[See Doctor Today]
    I -->|Routine| L[Schedule Appointment]
    I -->|Self-Care| M[Home Treatment]
    J --> N[Step 4: Care Recommendation]
    K --> N
    L --> N
    M --> N
    N --> O[Final Response + Disclaimer]
```

The Sequential Agent pattern chains four distinct steps, with each step's output feeding into the next. This enables thorough analysis that a single LLM call would miss.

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

### Step 2: Connect and Setup Collection

```python
import os
import json
import dspy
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
        # Load medical FAQ data
        with open("../data.json") as f:
            data = json.load(f)
        faqs = client.collections.get("MedicalFAQ")
        with faqs.batch.dynamic() as batch:
            for faq in data["medical_faqs"]:
                batch.add_object(properties=faq)
```

### Step 3: Define the Pipeline Signatures

Each step in the pipeline needs its own DSPy signature:

```python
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
```

**Key point:** Each signature has a specific focus. This separation enables better reasoning at each step.

### Step 4: Build the Triage Pipeline

```python
class SymptomTriagePipeline:
    def __init__(self, client, model="claude-sonnet-4-5"):
        self.client = client
        self.model = dspy.LM(f"anthropic/{model}")

    def search_medical_info(self, query: str) -> str:
        """Retrieve relevant medical context from vector database."""
        faqs = self.client.collections.get("MedicalFAQ")
        results = faqs.query.hybrid(query=query, limit=3)
        return "\n".join([
            obj.properties['answer'][:300]
            for obj in results.objects
        ])

    def triage(self, description: str) -> dict:
        # STEP 1: Analyze symptoms
        print("  Step 1: Analyzing symptoms...")
        analyzer = dspy.ChainOfThought(SymptomAnalysis)
        analysis = analyzer(description=description, lm=self.model)

        # STEP 2: Retrieve medical context
        print("  Step 2: Searching medical context...")
        medical_context = self.search_medical_info(analysis.symptoms)

        # STEP 3: Assess urgency
        print("  Step 3: Assessing urgency...")
        assessor = dspy.ChainOfThought(UrgencyAssessment)
        assessment = assessor(
            symptoms=analysis.symptoms,
            severity_indicators=analysis.severity_indicators,
            medical_context=medical_context,
            lm=self.model
        )

        # STEP 4: Generate recommendation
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
            "duration": analysis.duration,
            "urgency": assessment.urgency,
            "reasoning": assessment.reasoning,
            "recommendation": recommendation.recommendation,
            "disclaimer": recommendation.disclaimer
        }
```

**Key point:** The pipeline chains steps sequentially. Step 2 uses Step 1's output. Step 3 uses outputs from Steps 1 and 2. This creates rich context for each decision.

### Step 5: Run the Pipeline

```python
def main():
    print("=" * 60)
    print("Symptom Triage Pipeline")
    print("EDUCATIONAL DEMO ONLY - NOT MEDICAL ADVICE")
    print("=" * 60)

    client = get_client()
    setup_and_load(client)

    pipeline = SymptomTriagePipeline(client)

    cases = [
        "I've had a mild headache for two days, probably from stress",
        "Sudden severe chest pain and shortness of breath",
        "Recurring stomach issues after eating dairy for the past month",
    ]

    urgency_colors = {
        "emergency": "RED",
        "urgent": "ORANGE",
        "routine": "YELLOW",
        "self-care": "GREEN"
    }

    for case in cases:
        print(f"\nCase: {case}\n")
        result = pipeline.triage(case)

        print(f"\nUrgency: {result['urgency'].upper()}")
        print(f"Symptoms: {result['symptoms']}")
        print(f"Reasoning: {result['reasoning']}")
        print(f"Recommendation: {result['recommendation']}")
        print(f"\nDisclaimer: {result['disclaimer']}")
        print("-" * 60)

    client.close()

if __name__ == "__main__":
    main()
```

---

## Example Output

```
Case: I've had a mild headache for two days, probably from stress

  Step 1: Analyzing symptoms...
  Step 2: Searching medical context...
  Step 3: Assessing urgency...
  Step 4: Generating recommendation...

Urgency: SELF-CARE
Symptoms: Mild headache, 2 days duration, stress-related
Reasoning: Mild headache with clear trigger (stress), no concerning
features like sudden onset, visual changes, or fever. Duration is
within normal range for tension headaches.
Recommendation: Rest, hydration, over-the-counter pain relief if
needed. Consider stress management techniques. See a doctor if
symptoms worsen or persist beyond a week.

Disclaimer: This is general health information only. Always consult
a healthcare professional for personalized medical advice.

------------------------------------------------------------

Case: Sudden severe chest pain and shortness of breath

  Step 1: Analyzing symptoms...
  Step 2: Searching medical context...
  Step 3: Assessing urgency...
  Step 4: Generating recommendation...

Urgency: EMERGENCY
Symptoms: Severe chest pain (sudden onset), shortness of breath
Reasoning: Sudden severe chest pain combined with shortness of breath
are warning signs that could indicate a cardiac event, pulmonary
embolism, or other serious conditions requiring immediate evaluation.
Recommendation: CALL 911 OR GO TO EMERGENCY ROOM IMMEDIATELY. Do not
drive yourself. Chew an aspirin if available and not allergic.

Disclaimer: This is a potential medical emergency. Do not delay
seeking professional help.
```

---

## Common Issues

**Problem:** Pipeline takes too long to process
- **Solution:** The 4-step chain requires 4 LLM calls. Consider using a faster model for initial analysis steps, or caching common symptom patterns.

**Problem:** Urgency classification is inconsistent
- **Solution:** Add examples to your DSPy signature or use few-shot prompting. Consider adding explicit urgency criteria.

**Problem:** Medical context retrieval is too generic
- **Solution:** Improve your medical FAQ data with more specific conditions. Add metadata for symptom-to-condition mapping.

---

## Extending This Example

1. **Follow-up questions** - Add a step that asks clarifying questions when symptoms are ambiguous
2. **Risk factors** - Include patient history (age, conditions) in urgency assessment
3. **Multi-language** - Add translation layer for non-English symptom descriptions
4. **Audit trail** - Log each step's reasoning for compliance and review

---

## Conclusion

You've built a Sequential Agent pipeline for symptom triage that demonstrates:

- **Multi-step reasoning** breaks complex problems into manageable steps
- **Context accumulation** each step builds on previous analysis
- **Urgency classification** enables appropriate care routing
- **Structured outputs** via DSPy ensure consistent responses

**Important:** This tutorial is for educational purposes. Production medical triage systems require professional medical oversight, regulatory compliance, and extensive validation.

**Next:** [Tutorial 10 - Job Matcher Router](../../recruiting/10-job-matcher/) to see how Router Agents work in recruiting scenarios.

---

## Resources

- [Full implementation code](./implementation.py)
- [Weaviate Hybrid Search Docs](https://weaviate.io/developers/weaviate/search/hybrid)
- [DSPy ChainOfThought](https://dspy.ai/)
- [WHO Guidelines on Digital Health](https://www.who.int/publications/i/item/9789240029200)
