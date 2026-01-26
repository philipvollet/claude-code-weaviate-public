"""
Tutorial 11: Recruiter Research Assistant
=========================================
Multi-step candidate research using sequential agent.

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
    # Reuse setup from tutorial 10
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

    with open("../data.json") as f:
        data = json.load(f)

    jobs = client.collections.get("Jobs")
    if jobs.aggregate.over_all(total_count=True).total_count == 0:
        with jobs.batch.dynamic() as batch:
            for job in data["jobs"]:
                batch.add_object(properties={k: v for k, v in job.items() if k != "requirements"})

    candidates = client.collections.get("Candidates")
    if candidates.aggregate.over_all(total_count=True).total_count == 0:
        with candidates.batch.dynamic() as batch:
            for c in data["candidates"]:
                batch.add_object(properties={k: v for k, v in c.items() if k != "skills"})

def search_candidates(query: str) -> str:
    candidates = _client.collections.get("Candidates")
    results = candidates.query.hybrid(query=query, limit=3)
    return "\n".join([f"- {o.properties['name']}: {o.properties['summary'][:150]}..." for o in results.objects])

def get_job(title: str) -> str:
    jobs = _client.collections.get("Jobs")
    results = jobs.query.hybrid(query=title, limit=1)
    if results.objects:
        p = results.objects[0].properties
        return f"{p['title']} at {p['company']}: {p['description']}"
    return "Job not found"

class ResearchStep(dspy.Signature):
    """Research step for recruiting."""
    task: str = dspy.InputField()
    context: str = dspy.InputField()
    result: str = dspy.OutputField()
    next_action: str = dspy.OutputField(desc="Next step or 'done'")

class RecruiterAssistant:
    def __init__(self, model="claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")

    def research(self, job_title: str) -> dict:
        steps = []

        # Step 1: Get job details
        print("  Step 1: Getting job details...")
        job_info = get_job(job_title)
        steps.append({"step": "Job Analysis", "result": job_info})

        # Step 2: Find candidates
        print("  Step 2: Finding candidates...")
        candidates = search_candidates(job_title)
        steps.append({"step": "Candidate Search", "result": candidates})

        # Step 3: Generate summary
        print("  Step 3: Generating summary...")
        researcher = dspy.ChainOfThought(ResearchStep)
        summary = researcher(
            task="Summarize the best candidate matches",
            context=f"Job: {job_info}\n\nCandidates:\n{candidates}",
            lm=self.model
        )
        steps.append({"step": "Analysis", "result": summary.result})

        return {"steps": steps, "summary": summary.result}

def main():
    global _client

    print("=" * 60)
    print("Tutorial 11: Recruiter Research Assistant")
    print("=" * 60)

    _client = get_client()
    setup_and_load(_client)

    assistant = RecruiterAssistant()

    print("\n🔍 Researching: Senior Software Engineer role\n")
    result = assistant.research("Senior Software Engineer")

    for step in result["steps"]:
        print(f"\n📋 {step['step']}:")
        print(f"   {step['result'][:200]}...")

    print(f"\n✅ Summary:\n{result['summary']}")

    _client.close()

if __name__ == "__main__":
    main()
