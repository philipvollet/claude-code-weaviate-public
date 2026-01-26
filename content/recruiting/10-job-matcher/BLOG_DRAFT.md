# Build a Job-Candidate Matching System with Router Agents

> Create an intelligent recruiting assistant that matches candidates to jobs and jobs to candidates using semantic search.

**Pattern:** Router Agent | **Difficulty:** Beginner | **Time:** 30 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate Collections](https://weaviate.io/developers/weaviate/manage-data/collections) | Managing multiple collections for different entities |
| [Semantic Search for HR](https://weaviate.io/blog/vector-search-use-cases) | Vector search use cases including recruiting |
| [Query Agent Docs](https://weaviate.io/developers/agents/query-agent) | Weaviate's built-in agentic query service |
| [Hybrid Search Guide](https://weaviate.io/developers/weaviate/search/hybrid) | Combining semantic and keyword search |

---

## What You'll Learn

- How to build bi-directional matching (jobs to candidates, candidates to jobs)
- Using Router Agents to select between search tools
- Creating separate collections for different entity types
- Skills-based semantic search for recruiting
- Filtering candidates by experience and location

---

## Prerequisites

- Python 3.10+
- [Weaviate Cloud account](https://console.weaviate.cloud/) (free tier works)
- Anthropic API key (or OpenAI/Google alternative)
- Basic understanding of vector search

---

## The Problem

Recruiters face two fundamental challenges:

1. **Finding candidates for a job**: "I need senior Python developers with cloud experience"
2. **Finding jobs for a candidate**: "What positions match this React developer's skills?"

Traditional keyword search fails because:
- "Python expert" should match "Senior Python Developer"
- "AWS experience" should find candidates mentioning "cloud infrastructure"
- Skills are described differently across resumes and job postings

You need a system that understands semantic similarity and routes queries to the right search function.

---

## Architecture

```mermaid
flowchart LR
    A[User Query] --> B[Router Agent]
    B --> C{Analyze Intent}
    C -->|Find talent| D[find_candidates]
    C -->|Find openings| E[find_jobs]
    C -->|Job info| F[get_job_details]
    C -->|Candidate info| G[get_candidate_profile]
    D --> H[Candidates Collection]
    E --> I[Jobs Collection]
    F --> I
    G --> H
    H --> J[Response]
    I --> J
```

The Router Agent analyzes each query and selects one of four tools. Two collections (Jobs and Candidates) enable bi-directional matching.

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

### Step 2: Create Two Collections

Unlike single-collection tutorials, recruiting requires separate schemas for jobs and candidates:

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

def setup_collections(client):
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
                Property(name="remote", data_type=DataType.TEXT),
                Property(name="experience_level", data_type=DataType.TEXT),
            ]
        )

    # Candidates collection
    if not client.collections.exists("Candidates"):
        client.collections.create(
            name="Candidates",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="candidate_id", data_type=DataType.TEXT),
                Property(name="name", data_type=DataType.TEXT),
                Property(name="summary", data_type=DataType.TEXT),
                Property(name="current_title", data_type=DataType.TEXT),
                Property(name="experience_years", data_type=DataType.INT),
                Property(name="location", data_type=DataType.TEXT),
                Property(name="desired_salary", data_type=DataType.TEXT),
            ]
        )
```

**Key point:** Separate collections allow different schemas and independent vector spaces optimized for each entity type.

### Step 3: Define the Four Tools

```python
_client = None  # Global reference

def find_candidates(requirements: str, limit: int = 5) -> str:
    """Find candidates matching job requirements."""
    candidates = _client.collections.get("Candidates")
    results = candidates.query.hybrid(query=requirements, limit=int(limit))
    output = []
    for obj in results.objects:
        p = obj.properties
        output.append(
            f"- {p['name']} | {p['current_title']} | "
            f"{p['experience_years']}yr | {p['location']}"
        )
    return "\n".join(output) if output else "No matching candidates found"

def find_jobs(skills_or_preferences: str, limit: int = 5) -> str:
    """Find jobs matching candidate skills or preferences."""
    jobs = _client.collections.get("Jobs")
    results = jobs.query.hybrid(query=skills_or_preferences, limit=int(limit))
    output = []
    for obj in results.objects:
        p = obj.properties
        output.append(
            f"- {p['title']} at {p['company']} | "
            f"{p['salary_range']} | {p['remote']}"
        )
    return "\n".join(output) if output else "No matching jobs found"

def get_candidate_profile(name: str) -> str:
    """Get full profile for a candidate."""
    candidates = _client.collections.get("Candidates")
    results = candidates.query.hybrid(query=name, limit=1)
    if results.objects:
        p = results.objects[0].properties
        return (
            f"Name: {p['name']}\n"
            f"Title: {p['current_title']}\n"
            f"Experience: {p['experience_years']} years\n"
            f"Location: {p['location']}\n"
            f"Desired Salary: {p['desired_salary']}\n\n"
            f"Summary: {p['summary']}"
        )
    return "Candidate not found"

def get_job_details(job_title: str) -> str:
    """Get full details for a job."""
    jobs = _client.collections.get("Jobs")
    results = jobs.query.hybrid(query=job_title, limit=1)
    if results.objects:
        p = results.objects[0].properties
        return (
            f"Title: {p['title']}\n"
            f"Company: {p['company']}\n"
            f"Location: {p['location']} ({p['remote']})\n"
            f"Salary: {p['salary_range']}\n"
            f"Level: {p['experience_level']}\n\n"
            f"Description: {p['description']}"
        )
    return "Job not found"
```

**Key point:** `find_candidates` and `find_jobs` provide the bi-directional matching. The detail functions give full information when needed.

### Step 4: Create the Router Agent

```python
import dspy

class AgentResponse(dspy.Signature):
    """Recruiting assistant that helps match jobs and candidates."""
    message: str = dspy.InputField()
    available_tools: str = dspy.InputField()
    response: str = dspy.OutputField()
    tool: str = dspy.OutputField(desc="Tool to use or 'none'")
    tool_input: str = dspy.OutputField()

class JobMatcherAgent:
    def __init__(self, model="claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")
        self.tools = {
            "find_candidates": find_candidates,
            "find_jobs": find_jobs,
            "get_candidate_profile": get_candidate_profile,
            "get_job_details": get_job_details,
        }

    def chat(self, message: str) -> str:
        tools_desc = "\n".join([
            f"- {name}: {func.__doc__}"
            for name, func in self.tools.items()
        ])

        agent = dspy.ChainOfThought(AgentResponse)
        result = agent(
            message=message,
            available_tools=tools_desc,
            lm=self.model
        )

        if result.tool and result.tool != "none" and result.tool in self.tools:
            tool_result = self.tools[result.tool](result.tool_input)
            return f"{result.response}\n\n{tool_result}"
        return result.response
```

### Step 5: Load Data and Test

```python
def load_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    jobs = client.collections.get("Jobs")
    if jobs.aggregate.over_all(total_count=True).total_count == 0:
        with jobs.batch.dynamic() as batch:
            for job in data["jobs"]:
                # Exclude nested fields not in schema
                job_data = {k: v for k, v in job.items() if k != "requirements"}
                batch.add_object(properties=job_data)

    candidates = client.collections.get("Candidates")
    if candidates.aggregate.over_all(total_count=True).total_count == 0:
        with candidates.batch.dynamic() as batch:
            for cand in data["candidates"]:
                cand_data = {k: v for k, v in cand.items() if k != "skills"}
                batch.add_object(properties=cand_data)

def main():
    global _client

    print("=" * 60)
    print("Job-Candidate Matching Agent")
    print("=" * 60)

    _client = get_client()
    setup_collections(_client)
    load_data(_client)

    agent = JobMatcherAgent()

    queries = [
        "Find candidates for a senior Python developer role",
        "What jobs match someone with React and Node.js experience?",
        "Tell me about the Data Scientist position",
        "Show me Alex Chen's profile",
    ]

    for q in queries:
        print(f"\nQuery: {q}")
        response = agent.chat(q)
        print(f"\n{response}")
        print("-" * 60)

    _client.close()

if __name__ == "__main__":
    main()
```

---

## Example Output

```
Query: Find candidates for a senior Python developer role

I'll search for candidates with Python development experience.

- Sarah Mitchell | Senior Software Engineer | 7yr | San Francisco, CA
- James Wilson | Backend Developer | 5yr | Austin, TX
- Maria Garcia | Full Stack Developer | 4yr | Remote

------------------------------------------------------------

Query: What jobs match someone with React and Node.js experience?

Let me find positions matching those frontend and backend skills.

- Full Stack Engineer at TechCorp | $120k-160k | Hybrid
- Frontend Developer at StartupXYZ | $100k-130k | Remote
- Senior Web Developer at DigitalAgency | $110k-140k | On-site

------------------------------------------------------------

Query: Tell me about the Data Scientist position

Title: Data Scientist
Company: Analytics Corp
Location: New York, NY (Hybrid)
Salary: $130k-170k
Level: Mid-Senior

Description: Join our data science team to build predictive models
and drive business insights. Work with large datasets, ML frameworks,
and cross-functional teams.
```

---

## Common Issues

**Problem:** Candidates and jobs not matching semantically
- **Solution:** Ensure your `summary` and `description` fields contain rich text. Hybrid search combines vector similarity with keyword matching.

**Problem:** Wrong tool selected
- **Solution:** Review tool docstrings. Make them clearly distinct (e.g., "Find candidates" vs "Find jobs").

**Problem:** Data not loading
- **Solution:** Check the path to `data.json`. The implementation expects it at `../data.json` (parent directory).

---

## Extending This Example

1. **Add filtering** - Filter candidates by minimum experience years or location
2. **Skills matching** - Create a skills collection and match against explicit skill lists
3. **Salary alignment** - Check if candidate salary expectations match job ranges
4. **Interview scheduling** - Add a tool to schedule interviews between matched pairs

---

## Conclusion

You've built a bi-directional job matching system that demonstrates:

- **Router pattern** selects the right tool based on query intent
- **Dual collections** enable entity-specific schemas
- **Hybrid search** combines semantic and keyword matching
- **DSPy signatures** ensure structured, reliable tool selection

**Next:** [Tutorial 11 - Recruiter Assistant Pipeline](../11-recruiter-assistant/) to learn sequential agents for multi-step recruiting workflows.

---

## Resources

- [Full implementation code](./implementation.py)
- [Weaviate Hybrid Search Docs](https://weaviate.io/developers/weaviate/search/hybrid)
- [DSPy Documentation](https://dspy.ai/)
