"""
Tutorial 07: Context-Aware Support Agent with Memory
====================================================
Support agent that remembers customer history and preferences.

Run: python implementation.py
"""

import os
import json
from datetime import datetime
import dspy
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from weaviate.classes.query import Filter
from dotenv import load_dotenv

load_dotenv()

_client = None

def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )

def setup_collections(client):
    # Support Memory collection
    if not client.collections.exists("SupportMemory"):
        client.collections.create(
            name="SupportMemory",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="customer_id", data_type=DataType.TEXT),
                Property(name="memory", data_type=DataType.TEXT),
                Property(name="memory_type", data_type=DataType.TEXT),
                Property(name="created_at", data_type=DataType.TEXT),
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

def load_kb_data(client):
    with open("../data.json") as f:
        data = json.load(f)

    kb = client.collections.get("KnowledgeBase")
    if kb.aggregate.over_all(total_count=True).total_count == 0:
        with kb.batch.dynamic() as batch:
            for article in data["knowledge_base"]:
                batch.add_object(properties=article)

# DSPy Signatures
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
    new_memory: str = dspy.OutputField(desc="New fact to remember, or 'none' if nothing new")
    memory_type: str = dspy.OutputField(desc="Type: preference, issue, or context")

class ContextAwareSupportAgent:
    """Support agent with long-term customer memory."""

    def __init__(self, customer_id: str, model: str = "claude-sonnet-4-5"):
        self.customer_id = customer_id
        self.model = dspy.LM(f"anthropic/{model}")
        self.conversation_history = []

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

    def get_all_memories(self) -> list[str]:
        """Get all memories for this customer."""
        memories = _client.collections.get("SupportMemory")

        results = memories.query.fetch_objects(
            filters=Filter.by_property("customer_id").equal(self.customer_id),
            limit=20
        )

        return [obj.properties['memory'] for obj in results.objects]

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

    def chat(self, message: str) -> str:
        """Process customer message with full context."""

        # 1. Retrieve relevant memories
        memories = self.get_memories(message)
        memory_context = "\n".join(memories) if memories else "No previous interactions recorded."

        # 2. Search knowledge base
        kb_context = self.search_kb(message)

        # 3. Generate response
        responder = dspy.ChainOfThought(SupportResponse)
        result = responder(
            customer_context=memory_context,
            kb_context=kb_context,
            message=message,
            lm=self.model
        )

        # 4. Extract and store new memory
        conversation = f"Customer: {message}\nAgent: {result.response}"
        self.conversation_history.append(conversation)

        extractor = dspy.ChainOfThought(MemoryExtraction)
        memory_result = extractor(
            conversation=conversation,
            existing_memories=memory_context,
            lm=self.model
        )

        if memory_result.new_memory and memory_result.new_memory.lower() != "none":
            self.store_memory(memory_result.new_memory, memory_result.memory_type)
            print(f"  💾 Stored memory: {memory_result.new_memory[:50]}...")

        return result.response

def main():
    global _client

    print("=" * 60)
    print("Tutorial 07: Context-Aware Support Agent")
    print("=" * 60)

    _client = get_client()
    setup_collections(_client)
    load_kb_data(_client)

    # Simulate customer session
    customer_id = "CUST-DEMO-001"
    print(f"\n📋 Customer ID: {customer_id}")

    agent = ContextAwareSupportAgent(customer_id)

    # Demo conversation
    print("\n🎭 Demo: Multi-turn conversation with memory\n")
    print("-" * 60)

    demo_messages = [
        "Hi, I'm having trouble logging in after resetting my password",
        "I've tried multiple times but it keeps saying invalid credentials",
        "By the way, I prefer to receive updates via email, not SMS",
        "Can you also tell me about your API rate limits? I'm on the Pro plan",
    ]

    for msg in demo_messages:
        print(f"\n👤 Customer: {msg}")
        response = agent.chat(msg)
        print(f"\n🤖 Agent: {response}")
        print("-" * 60)

    # Show stored memories
    print("\n📚 Stored Memories for this customer:")
    for mem in agent.get_all_memories():
        print(f"  - {mem}")

    # New session - memories persist!
    print("\n" + "=" * 60)
    print("🔄 NEW SESSION - Testing memory persistence")
    print("=" * 60)

    agent2 = ContextAwareSupportAgent(customer_id)
    print("\n👤 Customer: Hi, I'm back. Did you fix my login issue?")
    response = agent2.chat("Hi, I'm back. Did you fix my login issue?")
    print(f"\n🤖 Agent: {response}")

    # Interactive mode
    print("\n" + "-" * 60)
    print("💬 Interactive mode (type 'quit' to exit, 'memories' to see stored)")

    while True:
        try:
            user_input = input("\n👤 You: ").strip()
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
            if user_input.lower() == 'memories':
                print("\n📚 Your memories:")
                for mem in agent2.get_all_memories():
                    print(f"  - {mem}")
                continue
            if not user_input:
                continue

            response = agent2.chat(user_input)
            print(f"\n🤖 Agent: {response}")

        except KeyboardInterrupt:
            break

    _client.close()
    print("\n\nGoodbye! 👋")

if __name__ == "__main__":
    main()
