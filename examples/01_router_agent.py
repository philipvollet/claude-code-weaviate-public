"""
Pattern 1: Router Agent
=======================
A basic agentic pattern where an LLM selects the appropriate tool based on user input.

This is the foundation of all agentic systems - the agent analyzes the user's
request and routes it to the correct tool for execution.

Run: python examples/01_router_agent.py
"""

# =============================================================================
# WEAVIATE CLOUD CONNECTION
# =============================================================================
# 1. Sign up at https://console.weaviate.cloud/ (free tier available)
# 2. Create a cluster and copy your credentials
# 3. Create .env file with WEAVIATE_URL and WEAVIATE_API_KEY

import os
import sys
from typing import Any, Dict, Callable, List, Tuple

# Add parent directory for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

# Weaviate connection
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
# AGENT RESPONSE STRUCTURE
# =============================================================================

class AgentResponse(dspy.Signature):
    """
    Defines the structure of the agent's response.
    The LLM will output these fields in a structured format.
    """
    # Input fields
    history: dspy.History = dspy.InputField()
    user_prompt: str = dspy.InputField()
    available_tools: str = dspy.InputField()

    # Output fields
    response: str = dspy.OutputField(
        description="Response to the user explaining your action or answering directly"
    )
    tool: str | None = dspy.OutputField(
        description="The tool to use. Return None if no tool is needed."
    )
    tool_inputs: Dict[str, Any] | None = dspy.OutputField(
        description="Inputs for the selected tool as a dictionary"
    )

# =============================================================================
# ROUTER AGENT CLASS
# =============================================================================

class RouterAgent:
    """
    A router agent that selects and executes tools based on user input.

    The agent:
    1. Receives a user prompt
    2. Analyzes available tools
    3. Selects the best tool (or none)
    4. Executes the tool and returns results
    """

    def __init__(self, model: str, tools: List[Callable] = []):
        self.tools = tools
        self.model = dspy.LM(model)
        self.agent = dspy.ChainOfThought(AgentResponse)
        self.conversation_history = dspy.History(messages=[])

    def add_conversation_history(self, message: str, response):
        """Store conversation for context."""
        self.conversation_history.messages.append({
            "user_prompt": message,
            **dict(response)
        })

    def get_tools_and_descriptions(self) -> str:
        """Format tool information for the LLM."""
        return "\n".join([
            f"{tool.__name__}:\n"
            f"  Description: {tool.__doc__ or 'No description'}\n"
            f"  Inputs: {tool.__annotations__}"
            for tool in self.tools
        ])

    def get_response(self, user_prompt: str) -> Tuple[str, Any]:
        """
        Process user input and return response with optional tool result.

        Args:
            user_prompt: The user's message

        Returns:
            Tuple of (agent_response, tool_result)
        """
        # Get LLM decision
        result = self.agent(
            history=self.conversation_history,
            user_prompt=user_prompt,
            available_tools=self.get_tools_and_descriptions(),
            lm=self.model,
        )

        # Store in history
        self.add_conversation_history(user_prompt, result)

        # Execute tool if selected
        tool_result = None
        if result.tool and result.tool != "None":
            tool_function = next(
                (t for t in self.tools if t.__name__ == result.tool),
                None
            )
            if tool_function:
                try:
                    tool_result = tool_function(**result.tool_inputs)
                except Exception as e:
                    tool_result = f"Error: {str(e)}"
            else:
                tool_result = f"Tool '{result.tool}' not found"

        return result.response, tool_result

# =============================================================================
# EXAMPLE TOOLS
# =============================================================================

def search_weaviate(query: str, limit: int = 3) -> str:
    """
    Search Weaviate for documents matching the query.
    Uses hybrid search combining vector and keyword matching.
    """
    client = get_weaviate_client()

    # Check if collection exists
    if not client.collections.exists("Documents"):
        client.close()
        return "No Documents collection found. Please create one first."

    collection = client.collections.get("Documents")
    response = collection.query.hybrid(query=query, limit=limit)

    results = [obj.properties for obj in response.objects]
    client.close()

    if not results:
        return f"No results found for: {query}"

    return str(results)


def get_collection_info() -> str:
    """
    Get information about available Weaviate collections.
    Lists all collections and their object counts.
    """
    client = get_weaviate_client()
    collections = client.collections.list_all()

    info = []
    for name in collections.keys():
        col = client.collections.get(name)
        count = col.aggregate.over_all(total_count=True).total_count
        info.append(f"{name}: {count} objects")

    client.close()

    if not info:
        return "No collections found in the cluster"

    return "\n".join(info)


def calculate(expression: str) -> str:
    """
    Evaluate a mathematical expression.
    Supports basic arithmetic: +, -, *, /, **, ()
    """
    try:
        # Safe evaluation of math expressions
        allowed_chars = set("0123456789+-*/(). ")
        if not all(c in allowed_chars for c in expression):
            return "Invalid expression. Only numbers and +, -, *, /, () allowed."
        result = eval(expression)
        return f"{expression} = {result}"
    except Exception as e:
        return f"Error evaluating '{expression}': {str(e)}"

# =============================================================================
# MAIN EXAMPLE
# =============================================================================

def main():
    print("\n" + "=" * 60)
    print("PATTERN 1: ROUTER AGENT")
    print("=" * 60)

    # Initialize agent with tools
    model = get_llm_model()
    print(f"\nUsing model: {model}")

    router = RouterAgent(
        model=model,
        tools=[search_weaviate, get_collection_info, calculate]
    )

    # Example queries
    queries = [
        "What collections are available in Weaviate?",
        "What is 25 * 4 + 100?",
        "Search for documents about authentication",
    ]

    for query in queries:
        print(f"\n{'─' * 60}")
        print(f"User: {query}")
        print("─" * 60)

        response, tool_result = router.get_response(query)

        print(f"Agent: {response}")
        if tool_result:
            print(f"Tool Result: {tool_result}")


if __name__ == "__main__":
    main()
