# Tutorial 10: Job-Candidate Matching with Router Agent

> Build a recruiting assistant that matches candidates to jobs using tool selection

## What You'll Learn
- Router pattern for HR use cases
- Bi-directional matching (job→candidates, candidate→jobs)
- Skills-based semantic search
- Filtering by experience and location

## Key Tools

1. **find_candidates**: Search candidates for a job requirement
2. **find_jobs**: Search jobs matching candidate skills
3. **get_job_details**: Full job description
4. **get_candidate_profile**: Complete candidate info

## Example Usage

```python
agent = JobMatcherAgent()

# Find candidates for a role
response = agent.chat("Find senior Python developers with AWS experience")

# Find jobs for a candidate
response = agent.chat("What jobs match someone with 5 years React and Node.js?")
```

---

*Full implementation in [implementation.py](./implementation.py)*
