"""
Pattern 7: Memory Agent
=======================
Using Weaviate as long-term memory for AI agents.

The agent stores and retrieves memories from Weaviate, enabling:
- Persistent context across conversations
- Personalization based on past interactions
- Avoiding redundant tool calls by caching results

Run: python examples/07_memory_agent.py
"""

# =============================================================================
# WEAVIATE CLOUD CONNECTION
# =============================================================================
# 1. Sign up at https://console.weaviate.cloud/ (free tier available)
# 2. Create a cluster and copy your credentials
# 3. Create .env file with WEAVIATE_URL and WEAVIATE_API_KEY

import os
import sys
from typing import Any, Dict, List, Tuple
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType

def get_weaviate_client():
    """Connect to Weaviate Cloud."""
    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )
    return client

# Verify connection
print("Connecting to Weaviate Cloud...")
client = get_weaviate_client()
print(f"Connected: {client.is_ready()}")
client.close()

# =============================================================================
# LLM SETUP
# =============================================================================

import dspy

def get_llm_model() -> str:
    """Get available LLM model."""
    if os.getenv("ANTHROPIC_API_KEY"):
        return "claude-sonnet-4-5"
    elif os.getenv("OPENAI_API_KEY"):
        return "gpt-4o"
    elif os.getenv("GEMINI_API_KEY"):
        return "gemini-2.0-flash"
    raise ValueError("No LLM API key found")

# =============================================================================
# MEMORY COLLECTION SETUP
# =============================================================================

def setup_memory_collection():
    """Create the AgentMemory collection if it doesn't exist."""
    client = get_weaviate_client()

    if not client.collections.exists("AgentMemory"):
        client.collections.create(
            name="AgentMemory",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="user_prompt", data_type=DataType.TEXT),
                Property(name="memory", data_type=DataType.TEXT),
                Property(name="session_id", data_type=DataType.TEXT),
                Property(name="created_at", data_type=DataType.TEXT),
            ]
        )
        print("Created AgentMemory collection")
    else:
        print("AgentMemory collection already exists")

    client.close()

# =============================================================================
# MEMORY OPERATIONS
# =============================================================================

def create_memory(user_prompt: str, memory: str, session_id: str = "default"):
    """
    Store a memory in Weaviate.

    Args:
        user_prompt: The original user question/request
        memory: The extracted key fact to remember
        session_id: Optional session identifier for multi-user support
    """
    client = get_weaviate_client()

    setup_memory_collection()

    collection = client.collections.get("AgentMemory")
    collection.data.insert({
        "user_prompt": user_prompt,
        "memory": memory,
        "session_id": session_id,
        "created_at": datetime.now().isoformat(),
    })

    client.close()
    print(f"  [Memory stored: {memory[:50]}...]")


def retrieve_memories(query: str, limit: int = 5, session_id: str = None) -> List[str]:
    """
    Retrieve relevant memories from Weaviate using semantic search.

    Args:
        query: The current user query to find relevant memories
        limit: Maximum number of memories to retrieve
        session_id: Optional filter for specific session

    Returns:
        List of relevant memory strings
    """
    client = get_weaviate_client()

    if not client.collections.exists("AgentMemory"):
        client.close()
        return []

    collection = client.collections.get("AgentMemory")

    # Semantic search for relevant memories
    if session_id:
        from weaviate.classes.query import Filter
        response = collection.query.near_text(
            query=query,
            limit=limit,
            filters=Filter.by_property("session_id").equal(session_id)
        )
    else:
        response = collection.query.near_text(
            query=query,
            limit=limit
        )

    memories = [obj.properties.get("memory", "") for obj in response.objects]
    client.close()

    return memories


def clear_memories(session_id: str = None):
    """Clear all memories (optionally for a specific session)."""
    client = get_weaviate_client()

    if client.collections.exists("AgentMemory"):
        client.collections.delete("AgentMemory")
        print("Cleared all memories")

    client.close()

# =============================================================================
# MEMORY-ENHANCED AGENT
# =============================================================================

class MemoryCreation(dspy.Signature):
    """Extract a memory from a conversation exchange."""
    user_prompt: str = dspy.InputField()
    assistant_response: str = dspy.InputField()

    memory: str = dspy.OutputField(
        description="A single, concise fact extracted from this exchange. "
        "Focus on information useful for future conversations."
    )


class AgentResponse(dspy.Signature):
    """Agent response with memory context."""
    user_prompt: str = dspy.InputField()
    memories: str = dspy.InputField(description="Relevant memories from past conversations")
    available_tools: str = dspy.InputField()

    response: str = dspy.OutputField()
    tool: str | None = dspy.OutputField()
    tool_inputs: Dict[str, Any] | None = dspy.OutputField()


class MemoryAgent:
    """
    An agent with persistent memory stored in Weaviate.

    Flow:
    1. Receive user input
    2. Retrieve relevant memories
    3. Generate response with memory context
    4. Extract and store new memory
    """

    def __init__(self, model: str, memory_model: str = None, session_id: str = "default"):
        self.model = dspy.LM(model)
        self.memory_model = dspy.LM(memory_model or model)
        self.session_id = session_id

        self.agent = dspy.ChainOfThought(AgentResponse)
        self.memory_extractor = dspy.Predict(MemoryCreation)

        # Setup memory collection
        setup_memory_collection()

    def get_response(self, user_prompt: str, tools: List = []) -> str:
        """
        Process user input with memory enhancement.
        """
        # Step 1: Retrieve relevant memories
        memories = retrieve_memories(user_prompt, limit=5, session_id=self.session_id)
        memories_str = "\n".join(memories) if memories else "No relevant memories found."

        print(f"\n  Retrieved {len(memories)} memories")
        if memories:
            for m in memories[:2]:
                print(f"    - {m[:60]}...")

        # Step 2: Generate response with memory context
        tools_str = "\n".join([
            f"{t.__name__}: {t.__doc__ or 'No description'}"
            for t in tools
        ]) if tools else "No tools available."

        result = self.agent(
            user_prompt=user_prompt,
            memories=memories_str,
            available_tools=tools_str,
            lm=self.model,
        )

        # Step 3: Execute tool if selected
        tool_result = None
        if result.tool and result.tool != "None" and tools:
            tool_func = next((t for t in tools if t.__name__ == result.tool), None)
            if tool_func:
                try:
                    tool_result = tool_func(**(result.tool_inputs or {}))
                except Exception as e:
                    tool_result = f"Error: {str(e)}"

        # Step 4: Extract and store new memory
        full_response = result.response
        if tool_result:
            full_response += f"\n[Tool result: {tool_result}]"

        memory_result = self.memory_extractor(
            user_prompt=user_prompt,
            assistant_response=full_response,
            lm=self.memory_model,
        )

        create_memory(user_prompt, memory_result.memory, self.session_id)

        return result.response

# =============================================================================
# EXAMPLE TOOLS
# =============================================================================

def get_user_preferences() -> str:
    """Get the user's stored preferences."""
    return "User prefers: dark mode, Python code examples, concise explanations"


def search_docs(query: str) -> str:
    """Search documentation for a topic."""
    return f"Found 3 docs about '{query}': Getting Started, API Reference, Best Practices"

# =============================================================================
# MAIN EXAMPLE
# =============================================================================

def main():
    print("\n" + "=" * 60)
    print("PATTERN 7: MEMORY AGENT")
    print("=" * 60)

    model = get_llm_model()
    print(f"\nUsing model: {model}")

    # Clear memories for clean demo
    print("\nClearing previous memories for demo...")
    clear_memories()

    # Create memory-enhanced agent
    agent = MemoryAgent(
        model=model,
        session_id="demo_session"
    )

    # Simulate a conversation where memory builds up
    conversation = [
        "My name is Alex and I'm learning about vector databases.",
        "What are the main benefits of vector search?",
        "Can you remind me what I told you about myself?",
        "What topic was I learning about?",
    ]

    tools = [get_user_preferences, search_docs]

    for i, message in enumerate(conversation, 1):
        print(f"\n{'═' * 60}")
        print(f"Turn {i}")
        print(f"{'═' * 60}")
        print(f"User: {message}")

        response = agent.get_response(message, tools)

        print(f"\nAgent: {response}")

    # Show final memories
    print(f"\n{'═' * 60}")
    print("FINAL MEMORIES IN WEAVIATE")
    print("═" * 60)

    client = get_weaviate_client()
    if client.collections.exists("AgentMemory"):
        collection = client.collections.get("AgentMemory")
        response = collection.query.fetch_objects(limit=10)

        for i, obj in enumerate(response.objects, 1):
            print(f"{i}. {obj.properties.get('memory')}")

    client.close()


if __name__ == "__main__":
    main()
