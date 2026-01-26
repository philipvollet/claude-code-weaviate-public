# Agentic Workflows with Weaviate

> A comprehensive guide to building production-ready AI agents powered by Weaviate vector database.

## Table of Contents

1. [Introduction](#introduction)
2. [Connecting to Weaviate Cloud](#connecting-to-weaviate-cloud)
3. [Pattern Overview](#pattern-overview)
4. [Pattern 1: Router Agent](#pattern-1-router-agent)
5. [Pattern 2: Sequential Multi-Agent](#pattern-2-sequential-multi-agent)
6. [Pattern 3: Naive RAG](#pattern-3-naive-rag)
7. [Pattern 4: Hierarchical RAG](#pattern-4-hierarchical-rag)
8. [Pattern 5: Weaviate Query Agent](#pattern-5-weaviate-query-agent)
9. [Pattern 6: Elysia Framework](#pattern-6-elysia-framework)
10. [Pattern 7: Memory Pattern](#pattern-7-memory-pattern)
11. [Advanced Techniques](#advanced-techniques)
12. [Resources](#resources)

---

## Introduction

Agentic AI systems combine Large Language Models (LLMs) with tools and external data sources to accomplish complex tasks autonomously. This guide covers seven production-ready patterns for building agents with **Weaviate** as the vector database backbone.

### What You'll Learn

- How to connect agents to Weaviate Cloud
- Seven distinct agentic patterns from simple to advanced
- System prompts optimized for each workflow
- Weaviate schemas designed for agentic use cases
- Runnable Python code examples

### Prerequisites

- Python 3.10+
- Weaviate Cloud account ([free tier available](https://console.weaviate.cloud/))
- LLM API key (Anthropic, OpenAI, or Google)

---

## Connecting to Weaviate Cloud

Every agentic workflow in this guide connects to **Weaviate Cloud**. This section shows you how to establish that connection.

### Step 1: Create a Weaviate Cloud Cluster

1. Go to [console.weaviate.cloud](https://console.weaviate.cloud/)
2. Sign up or log in
3. Click **Create Cluster**
4. Choose the free Sandbox tier for development
5. Copy your **Cluster URL** and **API Key**

### Step 2: Configure Environment

Create a `.env` file in your project root:

```bash
# .env
WEAVIATE_URL=https://your-cluster-id.weaviate.network
WEAVIATE_API_KEY=your-api-key-here

# LLM Provider (choose one)
ANTHROPIC_API_KEY=sk-ant-...
# OPENAI_API_KEY=sk-...
# GEMINI_API_KEY=...
```

### Step 3: Connect with Python

```python
import os
import weaviate
from weaviate.classes.init import Auth
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Connect to Weaviate Cloud
client = weaviate.connect_to_weaviate_cloud(
    cluster_url=os.getenv("WEAVIATE_URL"),
    auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
)

# Verify connection
print(f"Connected: {client.is_ready()}")  # Should print: Connected: True

# Always close when done
client.close()
```

### Connection Helper

All examples in this guide use the shared utility:

```python
from weaviate_utils import get_weaviate_client

client = get_weaviate_client()
# ... use client ...
client.close()
```

---

## Pattern Overview

| # | Pattern | Complexity | Use Case |
|---|---------|------------|----------|
| 1 | [Router Agent](#pattern-1-router-agent) | Beginner | Tool selection based on user intent |
| 2 | [Sequential Multi-Agent](#pattern-2-sequential-multi-agent) | Intermediate | Multi-step task completion |
| 3 | [Naive RAG](#pattern-3-naive-rag) | Beginner | Simple Q&A over documents |
| 4 | [Hierarchical RAG](#pattern-4-hierarchical-rag) | Advanced | Complex queries with filters |
| 5 | [Query Agent](#pattern-5-weaviate-query-agent) | Beginner | Built-in Weaviate service |
| 6 | [Elysia Framework](#pattern-6-elysia-framework) | Intermediate | Decision tree orchestration |
| 7 | [Memory Pattern](#pattern-7-memory-pattern) | Intermediate | Long-term agent memory |

---

## Pattern 1: Router Agent

The Router Agent is the foundation of agentic systems. An LLM analyzes user input and selects the appropriate tool to execute.

### Flow Diagram

```mermaid
flowchart LR
    A[User Input] --> B[Router Agent]
    B --> C{Select Tool}
    C -->|Tool A| D[Execute Tool A]
    C -->|Tool B| E[Execute Tool B]
    C -->|No Tool| F[Direct Response]
    D --> G[Return Result]
    E --> G
    F --> G
```

### System Prompt

```
You are a routing agent that selects the best tool for a user's request.

Given the user's input and available tools, you must:
1. Analyze the user's intent
2. Select the most appropriate tool (or None if no tool is needed)
3. Provide the correct inputs for the selected tool
4. Give a brief response explaining your action

Available tools will be provided with their descriptions and required inputs.
Always select None for the tool if the request can be answered directly.
```

### Weaviate Schema

```python
# Collection for storing tool definitions (optional - for dynamic tool loading)
from weaviate.classes.config import Configure, Property, DataType

client.collections.create(
    name="AgentTools",
    vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
    properties=[
        Property(name="name", data_type=DataType.TEXT),
        Property(name="description", data_type=DataType.TEXT),
        Property(name="parameters", data_type=DataType.TEXT),  # JSON string
    ]
)
```

### Code Example

See: [`examples/01_router_agent.py`](../examples/01_router_agent.py)

```python
import dspy
from typing import Any, Dict, Callable, List, Tuple
from weaviate_utils import get_weaviate_client, get_llm_model

# Define the agent response structure
class AgentResponse(dspy.Signature):
    history: dspy.History = dspy.InputField()
    user_prompt: str = dspy.InputField()
    available_tools: str = dspy.InputField()

    response: str = dspy.OutputField(
        description="Response to the user explaining your action"
    )
    tool: str | None = dspy.OutputField(
        description="The tool to use, or None if no tool needed"
    )
    tool_inputs: Dict[str, Any] | None = dspy.OutputField(
        description="Inputs for the selected tool"
    )

# Router Agent class
class RouterAgent:
    def __init__(self, model: str, tools: List[Callable] = []):
        self.tools = tools
        self.model = dspy.LM(model)
        self.agent = dspy.ChainOfThought(AgentResponse)
        self.conversation_history = dspy.History(messages=[])

    def get_response(self, user_prompt: str) -> Tuple[str, Any]:
        result = self.agent(
            history=self.conversation_history,
            user_prompt=user_prompt,
            available_tools=self._get_tool_descriptions(),
            lm=self.model,
        )
        # Execute tool if selected...
        return result.response, None
```

---

## Pattern 2: Sequential Multi-Agent

The Sequential Multi-Agent pattern extends the Router Agent with a loop that continues until the task is complete. The agent can call multiple tools in sequence.

### Flow Diagram

```mermaid
flowchart TD
    A[User Input] --> B[Initial Agent]
    B --> C{Tool Selected?}
    C -->|Yes| D[Execute Tool]
    D --> E[Followup Agent]
    E --> F{Task Complete?}
    F -->|No| C
    F -->|Yes| G[Final Response]
    C -->|No| G
```

### System Prompt (Followup)

```
You are a followup agent continuing a multi-step task.

You have just received the output from a tool execution.
Analyze the output and decide:
1. If more tools are needed to complete the user's request
2. If the task is complete and you can provide a final answer

Select the next tool if needed, or return None to indicate completion.
```

### Code Example

See: [`examples/02_sequential_agent.py`](../examples/02_sequential_agent.py)

```python
class AgentFollowup(dspy.Signature):
    history: dspy.History = dspy.InputField()
    tool_output: str = dspy.InputField(description="Output from previous tool")
    available_tools: str = dspy.InputField()

    response: str = dspy.OutputField()
    tool: str | None = dspy.OutputField()
    tool_inputs: Dict[str, Any] | None = dspy.OutputField()

# Sequential loop
max_iterations = 10
iteration = 0

while result.tool and iteration < max_iterations:
    tool_result = execute_tool(result.tool, result.tool_inputs)
    result = followup_agent(tool_output=tool_result, ...)
    iteration += 1
```

---

## Pattern 3: Naive RAG

Naive RAG (Retrieval-Augmented Generation) uses Weaviate as a simple retrieval tool. The agent queries the vector database and uses results to answer questions.

### Flow Diagram

```mermaid
flowchart LR
    A[User Question] --> B[Agent]
    B --> C[Weaviate Hybrid Search]
    C --> D[Retrieved Documents]
    D --> E[LLM Synthesizes Answer]
    E --> F[Response]
```

### System Prompt

```
You are a RAG agent with access to a document database.

When the user asks a question:
1. Use the retrieve_data tool to search for relevant documents
2. Analyze the retrieved documents
3. Synthesize a comprehensive answer based on the documents
4. Cite specific information from the documents when possible

If no relevant documents are found, acknowledge this and provide what help you can.
```

### Weaviate Schema

```python
from weaviate.classes.config import Configure, Property, DataType

client.collections.create(
    name="Documents",
    vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
    properties=[
        Property(name="content", data_type=DataType.TEXT),
        Property(name="title", data_type=DataType.TEXT),
        Property(name="source", data_type=DataType.TEXT),
        Property(name="timestamp", data_type=DataType.DATE),
    ]
)
```

### Code Example

See: [`examples/03_naive_rag.py`](../examples/03_naive_rag.py)

```python
from weaviate_utils import get_weaviate_client

def retrieve_data(query: str, limit: int = 5) -> str:
    """
    Search Weaviate for documents matching the query.
    Uses hybrid search (vector + keyword) for best results.
    """
    client = get_weaviate_client()
    collection = client.collections.get("Documents")

    response = collection.query.hybrid(
        query=query,
        limit=limit
    )

    results = [obj.properties for obj in response.objects]
    client.close()

    return str(results)
```

---

## Pattern 4: Hierarchical RAG

Hierarchical RAG uses a nested agent to construct sophisticated queries with filters. The outer agent decides what to search, while the inner agent builds the query.

### Flow Diagram

```mermaid
flowchart TD
    A[User Request] --> B[Router Agent]
    B --> C[Query Agent]
    C --> D[Analyze Schema]
    D --> E[Build Filters]
    E --> F[Construct Search]
    F --> G[Weaviate Query]
    G --> H[Results to Router]
    H --> I[Final Response]
```

### System Prompt (Query Agent)

```
You are a query construction agent for a vector database.

Given a user's search request and the database schema:
1. Extract the semantic search query
2. Identify any filters that should be applied
3. Determine the appropriate result limit

Schema fields and their types will be provided.
Construct filters using exact field names and appropriate operators.
```

### Weaviate Schema

```python
# Schema with filterable properties
client.collections.create(
    name="Communications",
    vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
    properties=[
        Property(name="content", data_type=DataType.TEXT),
        Property(name="author", data_type=DataType.TEXT),
        Property(name="sender_type", data_type=DataType.TEXT),  # "agent" or "customer"
        Property(name="conversation_id", data_type=DataType.TEXT),
        Property(name="timestamp", data_type=DataType.DATE),
    ]
)
```

### Code Example

See: [`examples/04_hierarchical_rag.py`](../examples/04_hierarchical_rag.py)

```python
from pydantic import BaseModel, Field
from typing import Literal, Any

class SearchFilter(BaseModel):
    field: str = Field(description="The field to filter on")
    operator: Literal["=", "!=", ">", "<"] = Field(description="Comparison operator")
    value: Any = Field(description="The value to compare against")

class Search(BaseModel):
    query: str = Field(description="Semantic search query")
    filters: list[SearchFilter] = Field(description="Filters to apply")
    limit: int = Field(description="Number of results")

# Query agent constructs Search object from natural language
```

---

## Pattern 5: Weaviate Query Agent

Weaviate provides a built-in **Query Agent** service that handles query construction automatically. It's the easiest way to add agentic RAG.

### Flow Diagram

```mermaid
flowchart LR
    A[Natural Language Query] --> B[Weaviate Query Agent]
    B --> C[Auto-select Collection]
    B --> D[Auto-construct Filters]
    B --> E[Execute Search]
    C & D & E --> F[Results + Answer]
```

### Setup

```python
# Install with agents support
# pip install "weaviate-client[agents]"

from weaviate.agents.query import QueryAgent

client = get_weaviate_client()

# Create Query Agent for your collections
qa = QueryAgent(
    client=client,
    collections=["Documents", "Communications"]
)
```

### Code Example

See: [`examples/05_query_agent.py`](../examples/05_query_agent.py)

```python
from weaviate_utils import get_weaviate_client
from weaviate.agents.query import QueryAgent

client = get_weaviate_client()

qa = QueryAgent(client=client, collections=["Communications"])

# Search only (retrieval)
response = qa.search("Find messages about payment issues from agents")
print(response.searches[0])  # Shows constructed query

# Ask (retrieval + answer)
response = qa.ask("What payment issues were reported last week?")
print(response.final_answer)

client.close()
```

---

## Pattern 6: Elysia Framework

Elysia is an open-source agentic framework that uses decision trees for orchestration. It includes built-in Weaviate integration.

### Flow Diagram

```mermaid
flowchart TD
    A[User Input] --> B[Elysia Tree]
    B --> C{Decision Node}
    C -->|Path 1| D[Tool A]
    C -->|Path 2| E[Tool B]
    C -->|Path 3| F[Query Tool]
    D & E & F --> G{More Decisions?}
    G -->|Yes| C
    G -->|No| H[Text Response]
```

### Setup

```python
import elysia

# Configure the LLM
elysia.configure(
    base_model="claude-sonnet-4-5",
    base_provider="anthropic",
    logging_level="ERROR"
)

# Preprocess collections for query tool
from elysia import preprocess
preprocess("Communications")
```

### Code Example

See: [`examples/06_elysia_example.py`](../examples/06_elysia_example.py)

```python
import elysia
from elysia.tools.text import FakeTextResponse

# Create decision tree
tree = elysia.Tree("empty", use_elysia_collections=False)
tree.add_tool(FakeTextResponse)

# Define custom tool
@elysia.tool
async def search_documents(query: str):
    """Search the document database."""
    client = get_weaviate_client()
    collection = client.collections.get("Documents")
    results = collection.query.hybrid(query=query, limit=5)
    client.close()
    return [obj.properties for obj in results.objects]

tree.add_tool(search_documents)

# Run
response, _ = tree("Find documents about API authentication")
print(response)
```

---

## Pattern 7: Memory Pattern

The Memory Pattern uses Weaviate to store and retrieve agent memories across conversations. This enables long-term context and personalization.

### Flow Diagram

```mermaid
flowchart TD
    A[User Input] --> B[Retrieve Memories]
    B --> C[Weaviate nearText]
    C --> D[Relevant Memories]
    D --> E[Agent + Context]
    E --> F[Generate Response]
    F --> G[Execute Tools]
    G --> H[Create Memory]
    H --> I[Store in Weaviate]
    F --> J[Response to User]
```

### System Prompt (Memory Creation)

```
You are a memory extraction agent.

Given a conversation exchange (user message and assistant response):
1. Identify the most important fact or piece of information
2. Extract it as a single, concise memory statement
3. Focus on information that would be useful in future conversations

The memory should be self-contained and understandable without context.
```

### Weaviate Schema

```python
client.collections.create(
    name="AgentMemory",
    vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
    properties=[
        Property(name="user_prompt", data_type=DataType.TEXT),
        Property(name="memory", data_type=DataType.TEXT),
        Property(name="timestamp", data_type=DataType.DATE),
        Property(name="session_id", data_type=DataType.TEXT),
    ]
)
```

### Code Example

See: [`examples/07_memory_agent.py`](../examples/07_memory_agent.py)

```python
from weaviate_utils import get_weaviate_client
from weaviate.classes.config import Configure

def create_memory(user_prompt: str, memory: str):
    """Store a memory in Weaviate."""
    client = get_weaviate_client()

    if not client.collections.exists("AgentMemory"):
        client.collections.create(
            "AgentMemory",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate()
        )

    collection = client.collections.get("AgentMemory")
    collection.data.insert({
        "user_prompt": user_prompt,
        "memory": memory
    })
    client.close()

def retrieve_memories(query: str, limit: int = 5) -> list[str]:
    """Retrieve relevant memories from Weaviate."""
    client = get_weaviate_client()

    if not client.collections.exists("AgentMemory"):
        return []

    collection = client.collections.get("AgentMemory")
    results = collection.query.near_text(query=query, limit=limit)

    memories = [obj.properties["memory"] for obj in results.objects]
    client.close()

    return memories
```

---

## Advanced Techniques

### Error Handling

```python
def safe_tool_execution(tool_func, **kwargs):
    """Execute a tool with error handling and retry."""
    max_retries = 3
    for attempt in range(max_retries):
        try:
            return tool_func(**kwargs)
        except Exception as e:
            if attempt == max_retries - 1:
                return f"Error: {str(e)}"
            # Optionally modify kwargs for retry
```

### Model Tiering

Use different models for different tasks to optimize cost:

```python
# Expensive model for complex routing
router_model = "claude-sonnet-4-5"

# Cheap model for simple extraction
memory_model = "claude-haiku-4-5"
```

### Connection Pooling

For production, maintain persistent connections:

```python
# Singleton client
_client = None

def get_client():
    global _client
    if _client is None:
        _client = get_weaviate_client()
    return _client
```

### Observability

Log agent decisions for debugging:

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("agent")

def log_decision(tool: str, inputs: dict, reasoning: str):
    logger.info(f"Tool: {tool}, Inputs: {inputs}, Reasoning: {reasoning}")
```

---

## Resources

### Weaviate

- [Weaviate Documentation](https://weaviate.io/developers/weaviate)
- [Query Agent Guide](https://weaviate.io/developers/agents/query-agent)
- [Weaviate Cloud Console](https://console.weaviate.cloud/)
- [Python Client Reference](https://weaviate.io/developers/weaviate/client-libraries/python)

### Agent Frameworks

- [DSPy Documentation](https://dspy.ai/)
- [Elysia GitHub](https://github.com/weaviate/elysia)
- [LangChain + Weaviate](https://python.langchain.com/docs/integrations/vectorstores/weaviate)

### LLM Providers

- [Anthropic Claude](https://docs.anthropic.com/)
- [OpenAI](https://platform.openai.com/docs)
- [Google AI](https://ai.google.dev/)

---

*Built with Weaviate and Claude Code*
