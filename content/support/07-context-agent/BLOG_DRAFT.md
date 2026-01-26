# Build a Context-Aware Support Agent with Long-Term Memory

> Create a support agent that remembers customer history, preferences, and past issues across sessions.

**Pattern:** Memory Agent | **Difficulty:** Intermediate | **Time:** 45 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate for Memory](https://weaviate.io/blog/what-is-agentic-rag) | Using vector DB for agent memory |
| [Building AI Agents](https://weaviate.io/blog/ai-agents) | Agent architecture patterns |
| [Filtering by User](https://weaviate.io/developers/weaviate/search/filters) | User-specific data retrieval |
| [Personalization Patterns](https://weaviate.io/blog/vector-search-use-cases) | Building personalized experiences |

---

## What You'll Learn

- Storing and retrieving customer memories in Weaviate
- Building context-aware responses
- Extracting and persisting important facts automatically
- Creating personalized support experiences

---

## Prerequisites

- Completed Tutorials 05-06 (understand Query Agent and RAG)
- Python 3.10+
- Weaviate Cloud account
- Anthropic API key

---

## The Problem

Customers hate repeating themselves:

- *"I already told you my plan type last time!"*
- *"Why don't you remember my preferences?"*
- *"We've discussed this issue three times!"*

Traditional chatbots start fresh each session. A **Memory Agent** remembers everything - plans, preferences, past issues - creating a seamless experience.

---

## Architecture

```mermaid
flowchart TD
    A[Customer Message] --> B[Retrieve Relevant Memories]
    B --> C[Search Knowledge Base]
    C --> D[Generate Response with Context]
    D --> E[Return Response]
    D --> F[Extract New Facts]
    F --> G[Store as Memories]

    style B fill:#9370DB
    style G fill:#9370DB
```

The key insight: Weaviate stores **memories as vectors**, so retrieval is based on **relevance**, not just recency.

---

## Step-by-Step Implementation

### Step 1: Create Memory Collection

```python
from weaviate.classes.config import Configure, Property, DataType

def setup_collections(client):
    # Customer memories
    if not client.collections.exists("SupportMemory"):
        client.collections.create(
            name="SupportMemory",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="customer_id", data_type=DataType.TEXT),
                Property(name="memory", data_type=DataType.TEXT),
                Property(name="memory_type", data_type=DataType.TEXT),  # preference, issue, context
                Property(name="created_at", data_type=DataType.TEXT),
            ]
        )

    # Knowledge base (same as before)
    if not client.collections.exists("KnowledgeBase"):
        # ... same setup as Tutorial 06
```

**Key point:** The `memory_type` field helps categorize memories (preferences vs issues vs general context).

### Step 2: Define Memory Signatures

```python
import dspy

class SupportResponse(dspy.Signature):
    """Generate a helpful support response using customer context."""

    customer_context: str = dspy.InputField(desc="What we know about this customer")
    kb_context: str = dspy.InputField(desc="Relevant knowledge base articles")
    message: str = dspy.InputField(desc="Customer's current message")

    response: str = dspy.OutputField(desc="Helpful, personalized response")


class MemoryExtraction(dspy.Signature):
    """Extract important facts to remember about this customer."""

    conversation: str = dspy.InputField(desc="The conversation exchange")
    existing_memories: str = dspy.InputField(desc="What we already know")

    new_memory: str = dspy.OutputField(desc="New fact to remember, or 'none'")
    memory_type: str = dspy.OutputField(desc="Type: preference, issue, or context")
```

### Step 3: Build the Memory Agent

```python
from weaviate.classes.query import Filter
from datetime import datetime

class ContextAwareSupportAgent:
    """Support agent with long-term customer memory."""

    def __init__(self, customer_id: str, model: str = "claude-sonnet-4-5"):
        self.customer_id = customer_id
        self.model = dspy.LM(f"anthropic/{model}")

    def get_memories(self, query: str, limit: int = 5) -> list[str]:
        """Retrieve relevant memories for this customer."""
        memories = _client.collections.get("SupportMemory")

        results = memories.query.hybrid(
            query=query,
            filters=Filter.by_property("customer_id").equal(self.customer_id),
            limit=limit
        )

        return [
            f"[{obj.properties.get('memory_type', 'context')}] {obj.properties['memory']}"
            for obj in results.objects
        ]

    def store_memory(self, memory: str, memory_type: str = "context"):
        """Store a new memory for this customer."""
        memories = _client.collections.get("SupportMemory")

        memories.data.insert({
            "customer_id": self.customer_id,
            "memory": memory,
            "memory_type": memory_type,
            "created_at": datetime.now().isoformat()
        })

    def search_kb(self, query: str, limit: int = 2) -> str:
        """Search knowledge base for relevant articles."""
        kb = _client.collections.get("KnowledgeBase")
        results = kb.query.hybrid(query=query, limit=limit)

        if not results.objects:
            return "No relevant articles found."

        return "\n\n".join([
            f"**{obj.properties['title']}**: {obj.properties['content'][:300]}..."
            for obj in results.objects
        ])
```

### Step 4: Implement the Chat Loop

```python
def chat(self, message: str) -> str:
    """Process customer message with full context."""

    # 1. Retrieve relevant memories
    memories = self.get_memories(message)
    memory_context = "\n".join(memories) if memories else "No previous interactions."

    # 2. Search knowledge base
    kb_context = self.search_kb(message)

    # 3. Generate personalized response
    responder = dspy.ChainOfThought(SupportResponse)
    result = responder(
        customer_context=memory_context,
        kb_context=kb_context,
        message=message,
        lm=self.model
    )

    # 4. Extract and store new memory
    conversation = f"Customer: {message}\nAgent: {result.response}"

    extractor = dspy.ChainOfThought(MemoryExtraction)
    memory_result = extractor(
        conversation=conversation,
        existing_memories=memory_context,
        lm=self.model
    )

    # Only store if there's something new
    if memory_result.new_memory and memory_result.new_memory.lower() != "none":
        self.store_memory(memory_result.new_memory, memory_result.memory_type)
        print(f"  [Stored memory: {memory_result.new_memory[:50]}...]")

    return result.response
```

### Step 5: Test Memory Persistence

```python
def main():
    global _client

    _client = get_client()
    setup_collections(_client)
    load_kb_data(_client)

    customer_id = "CUST-001"

    # First session
    print("SESSION 1")
    agent = ContextAwareSupportAgent(customer_id)

    messages = [
        "I'm having trouble logging in",
        "I've tried multiple times but it fails",
        "By the way, I prefer email updates, not SMS",
        "I'm on the Pro plan",
    ]

    for msg in messages:
        print(f"\nCustomer: {msg}")
        response = agent.chat(msg)
        print(f"Agent: {response}")

    # New session - memories persist!
    print("\n\nSESSION 2 - Testing memory")
    agent2 = ContextAwareSupportAgent(customer_id)

    print("\nCustomer: Hi, I'm back. Did you fix my login issue?")
    response = agent2.chat("Hi, I'm back. Did you fix my login issue?")
    print(f"Agent: {response}")
    # Agent should reference the previous login issue!

    _client.close()
```

---

## Example Output

```
SESSION 1

Customer: I'm having trouble logging in
Agent: I'm sorry to hear you're having login issues. Let me help you troubleshoot.
First, have you tried resetting your password?
  [Stored memory: Customer is experiencing login problems]

Customer: I've tried multiple times but it fails
Agent: I understand this is frustrating. Let's try a few things...
  [Stored memory: Customer has tried multiple login attempts without success]

Customer: By the way, I prefer email updates, not SMS
Agent: Got it! I've noted your preference for email communications.
  [Stored memory: Customer prefers email over SMS for updates]

Customer: I'm on the Pro plan
Agent: Thank you for being a Pro customer! With your plan, you have access to priority support...
  [Stored memory: Customer is on Pro plan]

SESSION 2 - Testing memory

Customer: Hi, I'm back. Did you fix my login issue?
Agent: Welcome back! I see you were having login problems during our last conversation.
I've checked your account status. As a Pro plan customer, I can offer you priority
assistance. Let me look into this right now. Also, I'll send any updates to your
email as you prefer.
```

Notice how Session 2 references:
- The login issue from Session 1
- The Pro plan status
- The email preference

---

## Memory Types

| Type | Use Case | Example |
|------|----------|---------|
| `preference` | Communication, settings | "Prefers email over SMS" |
| `issue` | Problems, complaints | "Had login issues on Jan 15" |
| `context` | Account info, history | "Pro plan customer since 2023" |

---

## Common Issues

**Problem:** Agent stores too many memories
- **Solution:** Improve the MemoryExtraction signature to be more selective. Add "only store if truly important."

**Problem:** Irrelevant memories retrieved
- **Solution:** The hybrid search uses relevance. If results are poor, check your query or add more specific memory content.

**Problem:** Memory conflicts (outdated info)
- **Solution:** Add timestamps and prefer recent memories, or implement memory updates/deletions.

---

## Extending This Example

1. **Memory decay** - Reduce relevance of old memories
2. **Memory consolidation** - Merge related memories
3. **Memory sharing** - Transfer context between agents
4. **Privacy controls** - Let customers view/delete their memories

---

## Conclusion

Memory agents transform support from reactive to proactive. Key concepts:

- **Vector storage** enables relevance-based memory retrieval
- **Customer ID filtering** isolates memories per user
- **Automatic extraction** captures important facts without explicit logging
- **Persistence across sessions** creates continuity

This pattern applies beyond support - anywhere personalization matters.

**Next:** [Tutorial 08 - Medical FAQ](../../healthcare/08-medical-faq/) for RAG in healthcare.

---

## Resources

- [Full implementation code](./implementation.py)
- [Memory Pattern Guide](../../../docs/agentic_workflows_guide.md#pattern-7-memory-agent)
- [Weaviate Filters](https://weaviate.io/developers/weaviate/search/filters)
