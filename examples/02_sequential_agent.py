"""
Pattern 2: Sequential Multi-Agent
=================================
An agent that can execute multiple tools in sequence until a task is complete.

The agent continues in a loop, calling tools and processing results, until it
determines the task is finished (no more tools needed).

Run: python examples/02_sequential_agent.py
"""

# =============================================================================
# WEAVIATE CLOUD CONNECTION
# =============================================================================
# 1. Sign up at https://console.weaviate.cloud/ (free tier available)
# 2. Create a cluster and copy your credentials
# 3. Create .env file with WEAVIATE_URL and WEAVIATE_API_KEY

import os
import sys
from typing import Any, Dict, Callable, List

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

import weaviate
from weaviate.classes.init import Auth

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
# AGENT SIGNATURES
# =============================================================================

class AgentResponse(dspy.Signature):
    """Initial response structure."""
    history: dspy.History = dspy.InputField()
    user_prompt: str = dspy.InputField()
    available_tools: str = dspy.InputField()

    response: str = dspy.OutputField(
        description="Update the user on progress, or provide final answer if done"
    )
    tool: str | None = dspy.OutputField(
        description="Next tool to use, or None if task is complete"
    )
    tool_inputs: Dict[str, Any] | None = dspy.OutputField(
        description="Inputs for the selected tool"
    )


class AgentFollowup(dspy.Signature):
    """Followup response after tool execution."""
    history: dspy.History = dspy.InputField()
    tool_output: str = dspy.InputField(description="Output from the previous tool")
    available_tools: str = dspy.InputField()

    response: str = dspy.OutputField(
        description="Update on progress or final answer"
    )
    tool: str | None = dspy.OutputField(
        description="Next tool to use, or None if task is complete"
    )
    tool_inputs: Dict[str, Any] | None = dspy.OutputField(
        description="Inputs for the next tool"
    )

# =============================================================================
# SEQUENTIAL ROUTER AGENT
# =============================================================================

class SequentialAgent:
    """
    An agent that executes tools sequentially until task completion.

    Flow:
    1. Initial request → Select first tool
    2. Execute tool → Analyze result
    3. If more work needed → Select next tool → Go to step 2
    4. If done → Return final response
    """

    def __init__(self, model: str, tools: List[Callable] = [], max_iterations: int = 10):
        self.tools = tools
        self.model = dspy.LM(model)
        self.agent = dspy.ChainOfThought(AgentResponse)
        self.followup_agent = dspy.ChainOfThought(AgentFollowup)
        self.conversation_history = dspy.History(messages=[])
        self.max_iterations = max_iterations

    def add_history(self, message: str, response):
        """Store conversation context."""
        self.conversation_history.messages.append({
            "message": message,
            **dict(response)
        })

    def get_tools_description(self) -> str:
        """Format tools for the LLM."""
        return "\n".join([
            f"{tool.__name__}:\n"
            f"  Description: {tool.__doc__ or 'No description'}\n"
            f"  Inputs: {tool.__annotations__}"
            for tool in self.tools
        ])

    def execute_tool(self, tool_name: str, inputs: dict) -> str:
        """Execute a tool by name."""
        tool_func = next(
            (t for t in self.tools if t.__name__ == tool_name),
            None
        )
        if not tool_func:
            return f"Error: Tool '{tool_name}' not found"

        try:
            return str(tool_func(**inputs))
        except Exception as e:
            return f"Error executing {tool_name}: {str(e)}"

    def get_response(self, user_prompt: str) -> str:
        """
        Process user request with sequential tool execution.

        Returns the final response after all tools have been executed.
        """
        # Initial agent call
        result = self.agent(
            history=self.conversation_history,
            user_prompt=user_prompt,
            available_tools=self.get_tools_description(),
            lm=self.model,
        )
        self.add_history(user_prompt, result)

        iteration = 0

        # Sequential loop
        while result.tool and result.tool != "None" and iteration < self.max_iterations:
            iteration += 1

            # Execute the selected tool
            tool_output = self.execute_tool(result.tool, result.tool_inputs or {})

            print(f"  [{iteration}] Tool: {result.tool}")
            print(f"      Input: {result.tool_inputs}")
            print(f"      Output: {tool_output[:100]}..." if len(tool_output) > 100 else f"      Output: {tool_output}")

            # Get followup decision
            result = self.followup_agent(
                history=self.conversation_history,
                tool_output=tool_output,
                available_tools=self.get_tools_description(),
                lm=self.model,
            )
            self.add_history(f"Tool output: {tool_output}", result)

        if iteration >= self.max_iterations:
            return f"{result.response}\n\n(Reached maximum iterations: {self.max_iterations})"

        return result.response

# =============================================================================
# EXAMPLE TOOLS
# =============================================================================

def search_documents(query: str, limit: int = 3) -> str:
    """
    Search Weaviate for documents matching the query.
    """
    client = get_weaviate_client()

    if not client.collections.exists("Documents"):
        client.close()
        return "Collection 'Documents' not found"

    collection = client.collections.get("Documents")
    response = collection.query.hybrid(query=query, limit=limit)

    results = [
        {"content": obj.properties.get("content", "")[:200]}
        for obj in response.objects
    ]
    client.close()

    return str(results) if results else "No documents found"


def count_objects(collection_name: str) -> str:
    """
    Count the number of objects in a Weaviate collection.
    """
    client = get_weaviate_client()

    if not client.collections.exists(collection_name):
        client.close()
        return f"Collection '{collection_name}' not found"

    collection = client.collections.get(collection_name)
    count = collection.aggregate.over_all(total_count=True).total_count
    client.close()

    return f"Collection '{collection_name}' has {count} objects"


def list_collections() -> str:
    """
    List all collections in the Weaviate cluster.
    """
    client = get_weaviate_client()
    collections = list(client.collections.list_all().keys())
    client.close()

    return f"Available collections: {collections}" if collections else "No collections found"


def summarize_text(text: str, max_length: int = 100) -> str:
    """
    Summarize a piece of text to a maximum length.
    (Simplified - in production, use an LLM for this)
    """
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."

# =============================================================================
# MAIN EXAMPLE
# =============================================================================

def main():
    print("\n" + "=" * 60)
    print("PATTERN 2: SEQUENTIAL MULTI-AGENT")
    print("=" * 60)

    model = get_llm_model()
    print(f"\nUsing model: {model}")

    agent = SequentialAgent(
        model=model,
        tools=[list_collections, count_objects, search_documents, summarize_text],
        max_iterations=5
    )

    # Multi-step query
    queries = [
        "List all collections, then count objects in each one",
        "Search for documents about APIs and summarize what you find",
    ]

    for query in queries:
        print(f"\n{'─' * 60}")
        print(f"User: {query}")
        print("─" * 60)
        print("\nExecution trace:")

        response = agent.get_response(query)

        print(f"\nFinal Response: {response}")


if __name__ == "__main__":
    main()
