# Build a Recruiter Research Assistant with Sequential Agents

> Create a multi-step pipeline that automates candidate research, analysis, and outreach preparation for recruiters.

**Pattern:** Sequential Agent | **Difficulty:** Intermediate | **Time:** 35 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate Agentic RAG](https://weaviate.io/blog/what-is-agentic-rag) | Understanding multi-step agentic patterns |
| [Building AI Agents](https://weaviate.io/blog/ai-agents) | Comprehensive guide to AI agent architectures |
| [Hybrid Search for Matching](https://weaviate.io/developers/weaviate/search/hybrid) | Combining semantic and keyword search |
| [DSPy Pipelines](https://dspy.ai/) | Building multi-step LLM pipelines |

---

## What You'll Learn

- How to build Sequential Agents for multi-step recruiting workflows
- Automating candidate research with chained operations
- Generating candidate-job fit analysis
- Creating structured outreach preparation
- Combining vector search with LLM reasoning

---

## Prerequisites

- Python 3.10+
- [Weaviate Cloud account](https://console.weaviate.cloud/) (free tier works)
- Anthropic API key (or OpenAI/Google alternative)
- Completed [Tutorial 10 - Job Matcher](../10-job-matcher/) recommended

---

## The Problem

Recruiters spend significant time on repetitive research tasks:

1. Understanding job requirements
2. Searching for matching candidates
3. Analyzing candidate-job fit
4. Identifying skill gaps
5. Preparing personalized outreach

Each step builds on the previous one. A Router Agent can't handle this because it selects only one tool. You need a Sequential Agent that chains multiple steps together.

---

## Architecture

```mermaid
flowchart TD
    A[Job Title Input] --> B[Step 1: Get Job Details]
    B --> C[Job Requirements]
    C --> D[Step 2: Search Candidates]
    D --> E[Candidate List]
    E --> F[Step 3: Analyze Fit]
    F --> G{For Each Candidate}
    G --> H[Skills Match]
    G --> I[Experience Fit]
    G --> J[Location Check]
    H --> K[Step 4: Generate Summary]
    I --> K
    J --> K
    K --> L[Research Report]
```

The Sequential Agent executes steps in order, passing each step's output to the next. This enables sophisticated multi-step workflows.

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

### Step 2: Set Up Collections (Reuse from Tutorial 10)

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
    # Jobs collection
    if not client.collections.exists("Jobs"):
        client.collections.create(
            name="Jobs",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="job_id", data_type=DataType.TEXT),
                Property(name="title", data_type=DataType.TEXT),
                Property(name="company", data_type=DataType.TEXT),
                Property(name="description", data_type=DataType.TEXT),
                Property(name="salary_range", data_type=DataType.TEXT),
                Property(name="location", data_type=DataType.TEXT),
            ]
        )

    # Candidates collection
    if not client.collections.exists("Candidates"):
        client.collections.create(
            name="Candidates",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="name", data_type=DataType.TEXT),
                Property(name="summary", data_type=DataType.TEXT),
                Property(name="current_title", data_type=DataType.TEXT),
                Property(name="experience_years", data_type=DataType.INT),
                Property(name="location", data_type=DataType.TEXT),
            ]
        )

    # Load data from shared data.json
    with open("../data.json") as f:
        data = json.load(f)

    jobs = client.collections.get("Jobs")
    if jobs.aggregate.over_all(total_count=True).total_count == 0:
        with jobs.batch.dynamic() as batch:
            for job in data["jobs"]:
                batch.add_object(properties={
                    k: v for k, v in job.items() if k != "requirements"
                })

    candidates = client.collections.get("Candidates")
    if candidates.aggregate.over_all(total_count=True).total_count == 0:
        with candidates.batch.dynamic() as batch:
            for c in data["candidates"]:
                batch.add_object(properties={
                    k: v for k, v in c.items() if k != "skills"
                })
```

### Step 3: Create Helper Search Functions

```python
_client = None  # Global reference

def search_candidates(query: str) -> str:
    """Search for candidates matching a query."""
    candidates = _client.collections.get("Candidates")
    results = candidates.query.hybrid(query=query, limit=3)
    return "\n".join([
        f"- {o.properties['name']}: {o.properties['summary'][:150]}..."
        for o in results.objects
    ])

def get_job(title: str) -> str:
    """Get job details by title."""
    jobs = _client.collections.get("Jobs")
    results = jobs.query.hybrid(query=title, limit=1)
    if results.objects:
        p = results.objects[0].properties
        return f"{p['title']} at {p['company']}: {p['description']}"
    return "Job not found"
```

### Step 4: Define the Research Signature

```python
class ResearchStep(dspy.Signature):
    """Research step for recruiting workflow."""
    task: str = dspy.InputField()
    context: str = dspy.InputField()
    result: str = dspy.OutputField()
    next_action: str = dspy.OutputField(desc="Next step or 'done'")
```

**Key point:** The signature includes `next_action` to support dynamic step chaining. The LLM can suggest what should happen next.

### Step 5: Build the Sequential Research Pipeline

```python
class RecruiterAssistant:
    def __init__(self, model="claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")

    def research(self, job_title: str) -> dict:
        steps = []

        # STEP 1: Get job details
        print("  Step 1: Getting job details...")
        job_info = get_job(job_title)
        steps.append({
            "step": "Job Analysis",
            "result": job_info
        })

        # STEP 2: Find matching candidates
        print("  Step 2: Finding candidates...")
        candidates = search_candidates(job_title)
        steps.append({
            "step": "Candidate Search",
            "result": candidates
        })

        # STEP 3: Analyze fit and generate summary
        print("  Step 3: Generating analysis...")
        researcher = dspy.ChainOfThought(ResearchStep)
        summary = researcher(
            task="Analyze candidate-job fit and summarize best matches",
            context=f"Job: {job_info}\n\nCandidates:\n{candidates}",
            lm=self.model
        )
        steps.append({
            "step": "Fit Analysis",
            "result": summary.result
        })

        return {
            "steps": steps,
            "summary": summary.result,
            "next_action": summary.next_action
        }
```

**Key point:** Each step's output becomes context for the next step. The final analysis considers both job requirements and candidate profiles together.

### Step 6: Run the Pipeline

```python
def main():
    global _client

    print("=" * 60)
    print("Recruiter Research Assistant")
    print("=" * 60)

    _client = get_client()
    setup_and_load(_client)

    assistant = RecruiterAssistant()

    print("\nResearching: Senior Software Engineer role\n")
    result = assistant.research("Senior Software Engineer")

    for step in result["steps"]:
        print(f"\n{step['step']}:")
        print(f"  {step['result'][:200]}...")

    print(f"\nSummary:\n{result['summary']}")
    print(f"\nSuggested Next Action: {result['next_action']}")

    _client.close()

if __name__ == "__main__":
    main()
```

---

## Example Output

```
Researching: Senior Software Engineer role

  Step 1: Getting job details...
  Step 2: Finding candidates...
  Step 3: Generating analysis...

Job Analysis:
  Senior Software Engineer at TechCorp: We're looking for an
  experienced engineer to lead backend development. Requirements
  include Python, distributed systems, and cloud architecture...

Candidate Search:
  - Sarah Mitchell: Senior engineer with 7 years Python experience,
    led migration to microservices architecture...
  - James Wilson: Backend developer specializing in Python and AWS,
    5 years building scalable APIs...
  - David Park: Full-stack developer with strong Python skills...

Fit Analysis:
  Based on the job requirements and candidate profiles:

  1. Sarah Mitchell (Best Match): Her 7 years of Python experience
     and microservices background align well with the distributed
     systems requirement. She has led similar initiatives.

  2. James Wilson (Strong Match): His AWS and API experience matches
     the cloud architecture needs. Slightly less senior but solid fit.

  3. David Park (Moderate Match): Good Python skills but more
     full-stack focused. May need to assess backend depth.

Summary:
Sarah Mitchell is the strongest candidate based on experience level
and technical alignment. Recommend scheduling a technical screen
to verify distributed systems expertise.

Suggested Next Action: Prepare personalized outreach for Sarah
Mitchell highlighting the microservices challenges at TechCorp.
```

---

## Common Issues

**Problem:** Steps are running out of order
- **Solution:** Ensure each step completes before the next begins. Don't use async without proper awaiting.

**Problem:** Context getting too long
- **Solution:** Summarize intermediate results before passing to the next step. Use `[:300]` truncation for previews.

**Problem:** LLM not understanding the accumulated context
- **Solution:** Structure your context clearly with headers like "Job:" and "Candidates:" to help the LLM parse it.

---

## Extending This Example

1. **Skill gap analysis** - Add a step that identifies missing skills for each candidate
2. **Outreach drafting** - Generate personalized email templates for top candidates
3. **Calendar integration** - Add interview scheduling as a final step
4. **Feedback loop** - Store recruiter feedback to improve future matching

---

## Conclusion

You've built a Sequential Agent for recruiting research that demonstrates:

- **Multi-step workflows** chain operations where each step builds on previous results
- **Context accumulation** enables richer analysis at each stage
- **Structured outputs** via DSPy ensure consistent research reports
- **Vector search** finds semantically similar candidates and jobs

**Next:** [Tutorial 12 - Legal Case Search](../../legal/12-case-search/) to see Naive RAG applied to legal document retrieval.

---

## Resources

- [Full implementation code](./implementation.py)
- [Weaviate Hybrid Search Docs](https://weaviate.io/developers/weaviate/search/hybrid)
- [DSPy ChainOfThought](https://dspy.ai/)
