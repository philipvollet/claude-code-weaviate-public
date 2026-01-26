# Build a Contract Analysis Pipeline with Sequential Agents

> Create a multi-step system that extracts clauses, identifies risks, and finds similar contracts for comparison.

**Pattern:** Sequential Agent | **Difficulty:** Intermediate | **Time:** 35 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate Agentic RAG](https://weaviate.io/blog/what-is-agentic-rag) | Understanding multi-step agentic patterns |
| [Building AI Agents](https://weaviate.io/blog/ai-agents) | Comprehensive guide to AI agent architectures |
| [Hybrid Search for Documents](https://weaviate.io/developers/weaviate/search/hybrid) | Finding similar contracts |
| [DSPy Signatures](https://dspy.ai/) | Structured extraction with LLMs |

---

## What You'll Learn

- How to build Sequential Agents for document analysis workflows
- Extracting key clauses from contract text
- Identifying potential risk areas automatically
- Finding similar contracts for comparison
- Multi-step legal document review pipelines

---

## Prerequisites

- Python 3.10+
- [Weaviate Cloud account](https://console.weaviate.cloud/) (free tier works)
- Anthropic API key (or OpenAI/Google alternative)
- Completed [Tutorial 12 - Legal Case Search](../12-case-search/) recommended

---

## The Problem

Contract review is time-consuming and error-prone. Legal teams need to:

1. Extract key clauses (liability, termination, IP rights)
2. Identify potential risks in unfavorable terms
3. Compare against similar contracts they've reviewed
4. Flag unusual provisions for closer review

A single LLM call can't handle all these steps effectively. You need a pipeline that processes contracts systematically.

---

## Architecture

```mermaid
flowchart TD
    A[Contract Text] --> B[Step 1: Find Similar]
    B --> C[Search LegalDocs]
    C --> D[Similar Contracts]
    D --> E[Step 2: Extract Clauses]
    E --> F[DSPy ClauseExtraction]
    F --> G[Key Clauses]
    F --> H[Risk Areas]
    G --> I[Analysis Report]
    H --> I
    D --> I
```

The Sequential Agent first finds similar contracts for context, then extracts and analyzes clauses with that comparison in mind.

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

### Step 2: Set Up Collection (Reuse from Tutorial 12)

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
                batch.add_object(properties={
                    k: v for k, v in doc.items()
                    if k not in ["key_issues", "doc_id", "jurisdiction", "year", "outcome"]
                })
```

### Step 3: Define the Clause Extraction Signature

```python
class ClauseExtraction(dspy.Signature):
    """Extract key clauses from contract text."""
    contract: str = dspy.InputField()
    clauses: str = dspy.OutputField(desc="Key clauses identified")
    risks: str = dspy.OutputField(desc="Potential risk areas")
```

**Key point:** The signature extracts both clauses and risks in a single call, enabling the LLM to reason about them together.

### Step 4: Build the Contract Analyzer Pipeline

```python
class ContractAnalyzer:
    def __init__(self, client, model="claude-sonnet-4-5"):
        self.client = client
        self.model = dspy.LM(f"anthropic/{model}")

    def find_similar(self, contract_type: str) -> str:
        """Find similar contracts for comparison."""
        docs = self.client.collections.get("LegalDocs")
        results = docs.query.hybrid(query=contract_type, limit=2)
        return "\n".join([
            f"- {o.properties['title']}"
            for o in results.objects
        ])

    def analyze(self, contract_text: str) -> dict:
        # STEP 1: Find similar contracts
        print("  Step 1: Finding similar contracts...")
        similar = self.find_similar(contract_text[:100])

        # STEP 2: Extract clauses and identify risks
        print("  Step 2: Extracting clauses and risks...")
        extractor = dspy.ChainOfThought(ClauseExtraction)
        result = extractor(
            contract=contract_text[:2000],  # Truncate for context limits
            lm=self.model
        )

        return {
            "similar_contracts": similar,
            "clauses": result.clauses,
            "risks": result.risks
        }
```

**Key point:** Step 1 provides comparison context. Step 2 does the heavy lifting of extraction and risk assessment.

### Step 5: Run the Pipeline

```python
def main():
    print("=" * 60)
    print("Contract Analysis Pipeline")
    print("=" * 60)

    client = get_client()
    setup_and_load(client)

    analyzer = ContractAnalyzer(client)

    sample_contract = """
    SOFTWARE LICENSE AGREEMENT

    This agreement grants the Licensee a non-exclusive license to use
    the Software subject to the following terms:

    1. GRANT OF LICENSE: Licensor grants Licensee a non-exclusive,
       non-transferable license to use the Software.

    2. LIMITATION OF LIABILITY: In no event shall Licensor be liable
       for any indirect, incidental, special, or consequential damages.

    3. TERM: This agreement is effective for 12 months from the
       effective date, with automatic renewal unless terminated with
       30 days written notice.

    4. INTELLECTUAL PROPERTY: All IP rights remain with Licensor.
       Licensee may not reverse engineer or modify the Software.

    5. INDEMNIFICATION: Licensee agrees to indemnify Licensor against
       all claims arising from Licensee's use of the Software.
    """

    print(f"\nAnalyzing contract...\n")
    result = analyzer.analyze(sample_contract)

    print(f"Similar contracts found:\n{result['similar_contracts']}")
    print(f"\nKey clauses extracted:\n{result['clauses']}")
    print(f"\nRisk areas identified:\n{result['risks']}")

    client.close()

if __name__ == "__main__":
    main()
```

---

## Example Output

```
Analyzing contract...

  Step 1: Finding similar contracts...
  Step 2: Extracting clauses and risks...

Similar contracts found:
- DataSoft v. Enterprise Solutions
- CloudTech License Dispute

Key clauses extracted:
1. LICENSE GRANT: Non-exclusive, non-transferable - standard terms
2. LIABILITY LIMITATION: Excludes indirect/consequential damages
3. TERM: 12-month auto-renewal with 30-day termination notice
4. IP RIGHTS: All IP retained by Licensor, no reverse engineering
5. INDEMNIFICATION: One-way indemnification favoring Licensor

Risk areas identified:
1. AUTO-RENEWAL CLAUSE: The automatic renewal provision could lock
   the organization into continued payments. Recommend adding a
   reminder system 45 days before renewal.

2. BROAD INDEMNIFICATION: The indemnification clause is one-sided.
   Consider negotiating mutual indemnification or limiting scope
   to direct claims arising from license misuse.

3. LIABILITY CAP ABSENT: While indirect damages are excluded, there's
   no cap on direct damages. Consider adding a liability cap tied
   to fees paid.

4. NO SOURCE CODE ACCESS: If Licensor goes out of business, there's
   no escrow provision for source code. Consider adding escrow terms
   for business continuity.
```

---

## Common Issues

**Problem:** Clause extraction misses important sections
- **Solution:** Ensure the contract text is properly formatted. Add section headers if the original lacks structure.

**Problem:** Risk assessment too generic
- **Solution:** Add examples to your DSPy signature or use few-shot prompting with specific risk types.

**Problem:** Similar contract search returns irrelevant results
- **Solution:** Use the first paragraph or contract type (e.g., "software license") as the search query instead of full text.

---

## Extending This Example

1. **Clause comparison** - Compare extracted clauses against your standard templates
2. **Redlining suggestions** - Generate specific language changes for risky clauses
3. **Compliance checking** - Add a step that checks against regulatory requirements
4. **Approval workflow** - Route high-risk contracts for additional review

---

## Conclusion

You've built a contract analysis pipeline that demonstrates:

- **Sequential processing** handles complex document analysis step by step
- **Similar contract search** provides comparison context
- **Structured extraction** identifies clauses and risks systematically
- **DSPy signatures** ensure consistent, actionable output

**Important:** This tutorial is for educational purposes. Production contract review systems require verification by legal professionals.

**Next:** [Tutorial 14 - Property Search](../../realestate/14-property-search/) to learn Hierarchical RAG for real estate filtering.

---

## Resources

- [Full implementation code](./implementation.py)
- [Weaviate Hybrid Search Docs](https://weaviate.io/developers/weaviate/search/hybrid)
- [DSPy Documentation](https://dspy.ai/)
