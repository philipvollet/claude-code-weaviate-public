# Automated Support Ticket Routing with Weaviate Query Agent

> Use Weaviate's built-in Query Agent to build a support dashboard that routes tickets automatically.

**Pattern:** Query Agent | **Difficulty:** Beginner | **Time:** 30 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Query Agent Docs](https://weaviate.io/developers/agents/query-agent) | Official Query Agent documentation |
| [Weaviate Agents](https://weaviate.io/developers/agents) | Overview of Weaviate's agentic services |
| [Multi-Collection Search](https://weaviate.io/developers/weaviate/search) | Searching across collections |
| [Weaviate Cloud Console](https://console.weaviate.cloud/) | Manage your Weaviate cluster |

---

## What You'll Learn

- How to use Weaviate's built-in Query Agent
- Natural language search across multiple collections
- Automatic ticket categorization and routing
- Getting AI-generated answers from your knowledge base

---

## Prerequisites

- Python 3.10+
- Weaviate Cloud account
- Basic understanding of support ticket workflows

---

## The Problem

Support teams face challenges every day:

- Tickets flood in and need quick categorization
- Agents waste time searching for similar past issues
- Knowledge base articles exist but are hard to find
- Priority assignment is inconsistent

Weaviate's **Query Agent** handles all of this with simple natural language queries - no custom agent code required.

---

## Architecture

```mermaid
flowchart LR
    A[Support Query] --> B[Query Agent]
    B --> C{Analyze Intent}
    C --> D[SupportTickets]
    C --> E[KnowledgeBase]
    D --> F[Combined Results]
    E --> F
    F --> G[AI-Generated Answer]

    style B fill:#4169E1
```

The Query Agent automatically:
- Understands your query intent
- Searches across multiple collections
- Generates relevant answers

---

## Step-by-Step Implementation

### Step 1: Set Up Collections

Create two collections - one for tickets, one for knowledge base:

```python
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType

def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )

def setup_collections(client):
    # Support Tickets
    if not client.collections.exists("SupportTickets"):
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
            ]
        )

    # Knowledge Base
    if not client.collections.exists("KnowledgeBase"):
        client.collections.create(
            name="KnowledgeBase",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="article_id", data_type=DataType.TEXT),
                Property(name="title", data_type=DataType.TEXT),
                Property(name="content", data_type=DataType.TEXT),
                Property(name="category", data_type=DataType.TEXT),
            ]
        )
```

### Step 2: Initialize Query Agent

```python
from weaviate.agents.query import QueryAgent

def create_support_dashboard(client):
    # Query Agent across both collections
    agent = QueryAgent(
        client=client,
        collections=["SupportTickets", "KnowledgeBase"]
    )
    return agent
```

**That's it!** The Query Agent handles search, filtering, and answer generation automatically.

### Step 3: Build Support Dashboard

```python
class SupportDashboard:
    """Support ticket management using Query Agent."""

    def __init__(self, client):
        self.client = client
        self.agent = QueryAgent(
            client=client,
            collections=["SupportTickets", "KnowledgeBase"]
        )

    def search_tickets(self, query: str) -> list[dict]:
        """Search tickets with natural language."""
        results = self.agent.search(query)
        return [
            obj.properties
            for obj in results.objects
            if 'ticket_id' in obj.properties  # Filter to tickets
        ]

    def get_urgent_tickets(self) -> list[dict]:
        """Find high priority open tickets."""
        return self.search_tickets(
            "high priority or critical tickets that are open"
        )

    def find_similar_tickets(self, description: str) -> list[dict]:
        """Find tickets similar to a description."""
        return self.search_tickets(description)

    def search_knowledge_base(self, query: str) -> list[dict]:
        """Search knowledge base articles."""
        results = self.agent.search(query)
        return [
            obj.properties
            for obj in results.objects
            if 'article_id' in obj.properties  # Filter to KB
        ]

    def suggest_solution(self, issue: str) -> str:
        """Get AI-generated solution from knowledge base."""
        response = self.agent.ask(
            f"What is the best solution for: {issue}"
        )
        return response.answer
```

### Step 4: Implement Ticket Routing

```python
def route_ticket(self, ticket_content: str) -> dict:
    """Suggest routing for a new ticket."""

    # Find related KB articles for category
    kb_results = self.search_knowledge_base(ticket_content)
    suggested_category = (
        kb_results[0].get('category', 'General')
        if kb_results else 'General'
    )

    # Check for priority indicators
    urgent_words = ['urgent', 'critical', 'down', 'broken', 'cannot']
    priority = 'high' if any(
        word in ticket_content.lower()
        for word in urgent_words
    ) else 'medium'

    # Find similar past tickets
    similar = self.find_similar_tickets(ticket_content)

    return {
        'suggested_category': suggested_category,
        'suggested_priority': priority,
        'similar_tickets': similar[:3],
        'relevant_articles': kb_results[:2]
    }
```

### Step 5: Test the Dashboard

```python
def main():
    client = get_client()
    setup_collections(client)
    load_data(client)  # Load your ticket and KB data

    dashboard = SupportDashboard(client)

    # Find urgent tickets
    print("URGENT TICKETS:")
    for ticket in dashboard.get_urgent_tickets():
        print(f"  [{ticket['priority']}] {ticket['title']}")

    # Search by issue type
    print("\nAUTHENTICATION ISSUES:")
    for ticket in dashboard.search_tickets("login password issues"):
        print(f"  - {ticket['title']}")

    # Route a new ticket
    new_ticket = "API returning 429 rate limit errors"
    routing = dashboard.route_ticket(new_ticket)
    print(f"\nNEW TICKET ROUTING:")
    print(f"  Category: {routing['suggested_category']}")
    print(f"  Priority: {routing['suggested_priority']}")

    # Get solution suggestion
    solution = dashboard.suggest_solution("Customer cannot login")
    print(f"\nSUGGESTED SOLUTION:\n  {solution}")

    client.close()
```

---

## Example Output

```
URGENT TICKETS:
  [critical] Production API completely down
  [high] Cannot process payments - blocking revenue
  [high] SSO integration broken after update

AUTHENTICATION ISSUES:
  - Customer cannot reset password
  - Login fails after password change
  - Two-factor authentication not working

NEW TICKET ROUTING:
  Category: API/Technical
  Priority: high

SUGGESTED SOLUTION:
  Based on our knowledge base, rate limit errors (429) typically
  occur when exceeding API quotas. Solutions:
  1. Check your current usage in the dashboard
  2. Implement exponential backoff in your code
  3. Consider upgrading your plan for higher limits
```

---

## Query Agent Capabilities

| Method | Use Case | Example |
|--------|----------|---------|
| `search(query)` | Find relevant objects | "billing issues from last week" |
| `ask(question)` | Get AI-generated answer | "How do I reset my password?" |

The Query Agent automatically:
- Parses natural language queries
- Applies relevant filters
- Searches across collections
- Generates coherent answers

---

## Common Issues

**Problem:** Query Agent returns results from wrong collection
- **Solution:** Filter results by checking for collection-specific fields (like `ticket_id` vs `article_id`)

**Problem:** Empty results for valid queries
- **Solution:** Make sure data is loaded and vectorizer is configured correctly

**Problem:** Ask method returns generic answers
- **Solution:** Ensure knowledge base content is detailed and relevant

---

## When to Use Query Agent

**Use it when:**
- You want quick natural language search
- You don't need custom tool definitions
- Multiple collections need unified search
- You want built-in answer generation

**Consider alternatives when:**
- You need complex multi-step workflows
- Custom tool logic is required
- You need fine-grained control over responses

---

## Extending This Example

1. **Priority escalation** - Auto-escalate if no response in X hours
2. **Agent assignment** - Match tickets to agent specialties
3. **SLA tracking** - Flag tickets approaching SLA breach
4. **Sentiment analysis** - Detect frustrated customers

---

## Conclusion

Weaviate's Query Agent provides a zero-code solution for intelligent search. Key benefits:

- **No agent code** - Just configure collections
- **Natural language** - Users query in plain English
- **Multi-collection** - Unified search across data types
- **Built-in answers** - AI generates responses automatically

**Next:** [Tutorial 06 - Knowledge Base Search](../06-kb-search/) for custom RAG implementation.

---

## Resources

- [Full implementation code](./implementation.py)
- [Weaviate Query Agent Docs](https://weaviate.io/developers/agents/query-agent)
- [Collections Guide](https://weaviate.io/developers/weaviate/manage-data/collections)
