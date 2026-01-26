# Tutorial 07: Context-Aware Support Agent with Memory

> Build a support agent that remembers customer history and preferences

## What You'll Learn
- Implementing the Memory Agent pattern
- Storing and retrieving conversation context
- Session-based memory isolation
- Building personalized support experiences

## The Pattern: Memory Agent

The Memory Agent stores important facts in Weaviate and retrieves them on each interaction, enabling personalized, context-aware conversations.

```
User Query + Retrieved Memories → Agent → Response + New Memory Stored
```

## Implementation Highlights

### Memory Schema

```python
client.collections.create(
    name="SupportMemory",
    properties=[
        Property(name="customer_id", data_type=DataType.TEXT),
        Property(name="memory", data_type=DataType.TEXT),
        Property(name="memory_type", data_type=DataType.TEXT),  # preference, issue, context
        Property(name="created_at", data_type=DataType.DATE),
    ]
)
```

### Memory Agent

```python
class ContextAwareSupportAgent:
    def __init__(self, customer_id: str):
        self.customer_id = customer_id

    def get_memories(self, query: str) -> list[str]:
        """Retrieve relevant memories for this customer."""
        memories = client.collections.get("SupportMemory")
        results = memories.query.hybrid(
            query=query,
            filters=Filter.by_property("customer_id").equal(self.customer_id),
            limit=5
        )
        return [obj.properties["memory"] for obj in results.objects]

    def store_memory(self, memory: str, memory_type: str):
        """Store a new memory."""
        memories = client.collections.get("SupportMemory")
        memories.data.insert({
            "customer_id": self.customer_id,
            "memory": memory,
            "memory_type": memory_type,
            "created_at": datetime.now().isoformat()
        })

    def chat(self, message: str) -> str:
        # 1. Retrieve relevant memories
        memories = self.get_memories(message)

        # 2. Generate response with context
        response = self.generate_with_context(message, memories)

        # 3. Extract and store new memories
        new_memory = self.extract_memory(message, response)
        if new_memory:
            self.store_memory(new_memory, "context")

        return response
```

## Use Cases

- **Returning customers**: "I see you had billing issues last month..."
- **Preference tracking**: Remember timezone, communication preferences
- **Issue continuity**: Track ongoing problems across sessions

---

*Full implementation in [implementation.py](./implementation.py)*
