# Tutorial 05: Automated Ticket Routing with Query Agent

> Use Weaviate's built-in Query Agent for natural language ticket search

## What You'll Learn
- Using Weaviate's Query Agent service
- Natural language queries without manual query construction
- Automatic filter detection and collection selection
- When to use Query Agent vs custom agents

## Prerequisites
- Weaviate Cloud account (Query Agent requires cloud)
- Python 3.9+
- Anthropic API key

## The Pattern: Query Agent

Weaviate's Query Agent is a built-in service that handles natural language queries automatically. No need to construct filters or write search logic—just ask questions in plain English.

```
"Show me high priority tickets from this week"
    ↓
[Query Agent]
    ↓
Automatic: filter(priority="high", created_at > this_week)
    ↓
Results
```

**When to use Query Agent:**
- Quick prototyping without custom agents
- Simple search applications
- When you want Weaviate to handle query logic

**Limitations:**
- Less control than custom agents
- Requires Weaviate Cloud
- Limited to search operations

## Architecture

```mermaid
flowchart LR
    A[Natural Language Query] --> B[Query Agent]
    B --> C[Analyze Intent]
    C --> D[Select Collections]
    D --> E[Build Filters]
    E --> F[Execute Search]
    F --> G[Return Results]
    B --> H[Optional: Generate Answer]
    H --> G
```

## Implementation

### Step 1: Set Up Collections

```python
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType

client = weaviate.connect_to_weaviate_cloud(
    cluster_url=os.getenv("WEAVIATE_URL"),
    auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
)

# Create Tickets collection
client.collections.create(
    name="SupportTickets",
    vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
    properties=[
        Property(name="ticket_id", data_type=DataType.TEXT),
        Property(name="title", data_type=DataType.TEXT),
        Property(name="content", data_type=DataType.TEXT),
        Property(name="status", data_type=DataType.TEXT),
        Property(name="priority", data_type=DataType.TEXT),
        Property(name="category", data_type=DataType.TEXT),
        Property(name="customer_name", data_type=DataType.TEXT),
        Property(name="created_at", data_type=DataType.DATE),
    ]
)
```

### Step 2: Initialize Query Agent

```python
from weaviate.agents.query import QueryAgent

# Create Query Agent with your collections
agent = QueryAgent(
    client=client,
    collections=["SupportTickets", "KnowledgeBase"]
)
```

### Step 3: Search with Natural Language

```python
# Simple search - returns matching objects
results = agent.search("high priority authentication issues")

for item in results.objects:
    print(f"- {item.properties['title']} ({item.properties['priority']})")
```

### Step 4: Ask Questions with Generated Answers

```python
# Ask with generated answer
response = agent.ask(
    "What are the most common issues customers are reporting this week?"
)

print(response.answer)
# Also access the source objects
for source in response.sources:
    print(f"  Source: {source.properties['title']}")
```

### Step 5: Build a Support Dashboard

```python
class SupportDashboard:
    def __init__(self, client):
        self.agent = QueryAgent(
            client=client,
            collections=["SupportTickets", "KnowledgeBase"]
        )

    def get_urgent_tickets(self) -> list:
        """Find tickets needing immediate attention."""
        results = self.agent.search(
            "high priority or critical tickets that are still open"
        )
        return [obj.properties for obj in results.objects]

    def find_similar_tickets(self, description: str) -> list:
        """Find tickets similar to a description."""
        results = self.agent.search(description)
        return [obj.properties for obj in results.objects]

    def suggest_solution(self, ticket_description: str) -> str:
        """Suggest a solution based on knowledge base."""
        response = self.agent.ask(
            f"Based on the knowledge base, how should we resolve: {ticket_description}"
        )
        return response.answer

    def summarize_category(self, category: str) -> str:
        """Get summary of tickets in a category."""
        response = self.agent.ask(
            f"Summarize the {category} tickets and common patterns"
        )
        return response.answer
```

## Example Queries

```python
dashboard = SupportDashboard(client)

# Find urgent tickets
urgent = dashboard.get_urgent_tickets()
print(f"Found {len(urgent)} urgent tickets")

# Find similar issues
similar = dashboard.find_similar_tickets(
    "Customer can't reset their password after multiple attempts"
)

# Get solution suggestion
solution = dashboard.suggest_solution(
    "API rate limiting errors even though under quota"
)
print(f"Suggested solution: {solution}")
```

## Query Agent Methods

| Method | Use Case | Returns |
|--------|----------|---------|
| `search(query)` | Find matching objects | Objects only |
| `ask(question)` | Get generated answer | Answer + sources |

## When to Use Custom Agents Instead

Choose **custom agents** (Router, Sequential, etc.) when you need:
- Multi-step workflows
- Custom tool integration
- Fine-grained control over search
- Complex business logic

Choose **Query Agent** when you need:
- Quick natural language search
- Simple Q&A over data
- Rapid prototyping
- Minimal code

## Extending This Example

1. **Ticket routing**: Automatically assign tickets to teams
2. **SLA monitoring**: Track response time requirements
3. **Trend analysis**: Identify emerging issues
4. **Auto-response**: Generate draft responses

## Resources

- [Query Agent Documentation](https://weaviate.io/developers/agents/query-agent)
- [Weaviate Cloud](https://console.weaviate.cloud)

---

*Next: [Knowledge Base Search](../06-kb-search/) with Naive RAG*
