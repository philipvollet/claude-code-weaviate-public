"""
Tutorial 10: Job-Candidate Matching with Router Agent
=====================================================
Recruiting assistant that matches candidates to jobs.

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

def setup_collections(client):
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

def load_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    jobs = client.collections.get("Jobs")
    if jobs.aggregate.over_all(total_count=True).total_count == 0:
        with jobs.batch.dynamic() as batch:
            for job in data["jobs"]:
                job_data = {k: v for k, v in job.items() if k != "requirements"}
                batch.add_object(properties=job_data)

    candidates = client.collections.get("Candidates")
    if candidates.aggregate.over_all(total_count=True).total_count == 0:
        with candidates.batch.dynamic() as batch:
            for cand in data["candidates"]:
                cand_data = {k: v for k, v in cand.items() if k != "skills"}
                batch.add_object(properties=cand_data)

# Tools
def find_candidates(requirements: str, limit: int = 5) -> str:
    """Find candidates matching job requirements."""
    candidates = _client.collections.get("Candidates")
    results = candidates.query.hybrid(query=requirements, limit=int(limit))
    output = []
    for obj in results.objects:
        p = obj.properties
        output.append(f"- {p['name']} | {p['current_title']} | {p['experience_years']}yr | {p['location']}")
    return "\n".join(output) if output else "No matching candidates found"

def find_jobs(skills_or_preferences: str, limit: int = 5) -> str:
    """Find jobs matching candidate skills or preferences."""
    jobs = _client.collections.get("Jobs")
    results = jobs.query.hybrid(query=skills_or_preferences, limit=int(limit))
    output = []
    for obj in results.objects:
        p = obj.properties
        output.append(f"- {p['title']} at {p['company']} | {p['salary_range']} | {p['remote']}")
    return "\n".join(output) if output else "No matching jobs found"

def get_candidate_profile(name: str) -> str:
    """Get full profile for a candidate."""
    candidates = _client.collections.get("Candidates")
    results = candidates.query.hybrid(query=name, limit=1)
    if results.objects:
        p = results.objects[0].properties
        return f"Name: {p['name']}\nTitle: {p['current_title']}\nExperience: {p['experience_years']} years\nLocation: {p['location']}\nDesired Salary: {p['desired_salary']}\n\nSummary: {p['summary']}"
    return "Candidate not found"

def get_job_details(job_title: str) -> str:
    """Get full details for a job."""
    jobs = _client.collections.get("Jobs")
    results = jobs.query.hybrid(query=job_title, limit=1)
    if results.objects:
        p = results.objects[0].properties
        return f"Title: {p['title']}\nCompany: {p['company']}\nLocation: {p['location']} ({p['remote']})\nSalary: {p['salary_range']}\nLevel: {p['experience_level']}\n\nDescription: {p['description']}"
    return "Job not found"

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
        tools_desc = "\n".join([f"- {n}: {f.__doc__}" for n, f in self.tools.items()])

        agent = dspy.ChainOfThought(AgentResponse)
        result = agent(message=message, available_tools=tools_desc, lm=self.model)

        if result.tool and result.tool != "none" and result.tool in self.tools:
            tool_result = self.tools[result.tool](result.tool_input)
            return f"{result.response}\n\n{tool_result}"
        return result.response

def main():
    global _client

    print("=" * 60)
    print("Tutorial 10: Job-Candidate Matching")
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
        print(f"\n🔍 {q}")
        response = agent.chat(q)
        print(f"\n{response}")
        print("-" * 60)

    _client.close()

if __name__ == "__main__":
    main()
