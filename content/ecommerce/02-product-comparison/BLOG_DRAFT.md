# Multi-Step Product Comparison with Sequential Agents

> Build an agent that chains multiple tool calls to research and compare products automatically.

**Pattern:** Sequential Agent | **Difficulty:** Intermediate | **Time:** 45 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate Agentic RAG](https://weaviate.io/blog/what-is-agentic-rag) | Understanding multi-step agentic patterns |
| [Building AI Agents](https://weaviate.io/blog/ai-agents) | Comprehensive guide to AI agent architectures |
| [Hybrid Search Guide](https://weaviate.io/developers/weaviate/search/hybrid) | Semantic + keyword search |
| [DSPy ChainOfThought](https://dspy.ai/) | Multi-step reasoning with DSPy |

---

## What You'll Learn

- How Sequential Agents differ from Router Agents
- Chaining multiple tool executions to complete complex tasks
- Managing iteration limits and termination conditions
- Building action history for context-aware decisions

---

## Prerequisites

- Completed [Tutorial 01](../01-product-search-router/) or understand Router Agents
- Python 3.10+
- Weaviate Cloud account
- Anthropic API key

---

## The Problem

A customer asks: *"Compare the best wireless headphones with the top smart speakers"*

A Router Agent can only execute ONE tool per query. But this task requires:
1. Search for headphones
2. Search for smart speakers
3. Get details on top options
4. Generate comparison

You need an agent that **keeps working until the task is complete**.

---

## Architecture

```mermaid
flowchart TD
    A[User: Compare products] --> B[Agent]
    B --> C{Need more info?}
    C -->|Yes| D[Select Tool]
    D --> E[Execute Tool]
    E --> F[Record Result]
    F --> G[Analyze Progress]
    G --> C
    C -->|No, done| H[Final Response]

    style C fill:#ffd700
    style H fill:#90EE90
```

The key difference: a **loop** that continues until the agent decides it has enough information.

---

## Step-by-Step Implementation

### Step 1: Define Two Signatures

Sequential agents need two signatures - one for the initial response, one for follow-up decisions:

```python
import dspy

class AgentResponse(dspy.Signature):
    """Initial analysis of user request."""

    user_message: str = dspy.InputField()
    available_tools: str = dspy.InputField()

    thinking: str = dspy.OutputField(desc="Step-by-step reasoning")
    response: str = dspy.OutputField(desc="Message to user")
    tool: str = dspy.OutputField(desc="Tool to use or 'none'")
    tool_input: str = dspy.OutputField(desc="Tool input")


class AgentFollowup(dspy.Signature):
    """Decide next step after tool execution."""

    original_request: str = dspy.InputField()
    actions_taken: str = dspy.InputField(desc="Tools executed and results")
    available_tools: str = dspy.InputField()

    thinking: str = dspy.OutputField(desc="What else is needed?")
    response: str = dspy.OutputField(desc="Updated response")
    tool: str = dspy.OutputField(desc="Next tool or 'none' if done")
    tool_input: str = dspy.OutputField(desc="Tool input")
```

**Key point:** The `actions_taken` field lets the agent see what it already did, preventing repetition.

### Step 2: Define Comparison Tools

```python
_client = None  # Global Weaviate client

def search_products(query: str, limit: int = 5) -> str:
    """
    Search for products matching a query.
    Use for finding products by category, features, or description.
    """
    products = _client.collections.get("Products")
    response = products.query.hybrid(query=query, limit=int(limit))

    results = []
    for obj in response.objects:
        p = obj.properties
        results.append(f"- {p['name']} | ${p['price']} | {p['rating']}/5")

    return "\n".join(results) if results else "No products found"


def get_product_details(product_name: str) -> str:
    """
    Get detailed information about a specific product.
    Use when you need full specs for comparison.
    """
    products = _client.collections.get("Products")
    response = products.query.hybrid(query=product_name, limit=1)

    if response.objects:
        p = response.objects[0].properties
        return (
            f"Name: {p['name']}\n"
            f"Brand: {p['brand']}\n"
            f"Price: ${p['price']}\n"
            f"Category: {p['category']}\n"
            f"Rating: {p['rating']}/5 ({p['review_count']} reviews)\n"
            f"Description: {p['description']}\n"
            f"In Stock: {'Yes' if p['in_stock'] else 'No'}"
        )
    return "Product not found"


def compare_products(product1: str, product2: str) -> str:
    """
    Compare two products side by side.
    Use after getting details on both products.
    """
    products = _client.collections.get("Products")

    p1 = products.query.hybrid(query=product1, limit=1)
    p2 = products.query.hybrid(query=product2, limit=1)

    if not p1.objects or not p2.objects:
        return "Could not find both products"

    a, b = p1.objects[0].properties, p2.objects[0].properties

    return (
        f"COMPARISON\n"
        f"{'='*50}\n"
        f"{'Feature':<15} | {a['name'][:15]:<15} | {b['name'][:15]:<15}\n"
        f"{'-'*50}\n"
        f"{'Price':<15} | ${a['price']:<14.2f} | ${b['price']:<14.2f}\n"
        f"{'Rating':<15} | {a['rating']:<15} | {b['rating']:<15}\n"
        f"{'Reviews':<15} | {a['review_count']:<15} | {b['review_count']:<15}\n"
        f"{'In Stock':<15} | {'Yes' if a['in_stock'] else 'No':<15} | {'Yes' if b['in_stock'] else 'No':<15}\n"
    )
```

### Step 3: Build the Sequential Agent

```python
class SequentialAgent:
    def __init__(self, model: str = "claude-sonnet-4-5", max_iterations: int = 5):
        self.model = dspy.LM(f"anthropic/{model}")
        self.max_iterations = max_iterations
        self.tools = {
            "search_products": search_products,
            "get_product_details": get_product_details,
            "compare_products": compare_products,
        }

    def _execute_tool(self, tool_name: str, tool_input: str) -> str:
        """Execute a tool and return its result."""
        if tool_name in self.tools:
            try:
                # Handle tools with multiple args
                if tool_name == "compare_products" and "," in tool_input:
                    parts = [p.strip() for p in tool_input.split(",")]
                    return self.tools[tool_name](parts[0], parts[1])
                return self.tools[tool_name](tool_input)
            except Exception as e:
                return f"Error: {e}"
        return "Unknown tool"

    def _get_tools_description(self) -> str:
        return "\n".join(
            f"- {name}: {func.__doc__.strip().split(chr(10))[0]}"
            for name, func in self.tools.items()
        )

    def chat(self, message: str) -> str:
        """Process message with multi-step execution."""

        tools_desc = self._get_tools_description()

        # Initial response
        agent = dspy.ChainOfThought(AgentResponse)
        result = agent(
            user_message=message,
            available_tools=tools_desc,
            lm=self.model
        )

        actions = []
        iteration = 0

        # Sequential execution loop
        while result.tool != "none" and iteration < self.max_iterations:
            print(f"  Step {iteration + 1}: {result.tool}({result.tool_input})")

            # Execute tool
            tool_result = self._execute_tool(result.tool, result.tool_input)
            actions.append(
                f"Tool: {result.tool}\n"
                f"Input: {result.tool_input}\n"
                f"Result:\n{tool_result}"
            )

            # Decide next step
            followup = dspy.ChainOfThought(AgentFollowup)
            result = followup(
                original_request=message,
                actions_taken="\n\n---\n\n".join(actions),
                available_tools=tools_desc,
                lm=self.model
            )

            iteration += 1

        return result.response
```

**Critical code:** The `while` loop with `max_iterations` prevents infinite loops.

### Step 4: Test Multi-Step Execution

```python
def main():
    global _client

    _client = get_client()
    setup_collection(_client)
    load_data(_client)

    agent = SequentialAgent(max_iterations=6)

    # Complex query requiring multiple steps
    query = (
        "I need to compare wireless headphones. Find the top options, "
        "get details on the best two, and give me a comparison."
    )

    print(f"Query: {query}\n")
    print("Agent working...\n")

    response = agent.chat(query)
    print(f"\nFinal Response:\n{response}")

    _client.close()
```

---

## Example Output

```
Query: Compare wireless headphones and smart speakers

Agent working...

  Step 1: search_products(wireless headphones)
  Step 2: search_products(smart speakers)
  Step 3: get_product_details(ProSound Wireless X500)
  Step 4: get_product_details(SmartHome Hub Pro)
  Step 5: compare_products(ProSound Wireless X500, SmartHome Hub Pro)

Final Response:
Based on my research, here's the comparison:

**Best Headphones:** ProSound Wireless X500 - $249.99, 4.7/5 rating
- Premium noise cancellation, 40-hour battery

**Best Smart Speaker:** SmartHome Hub Pro - $129.00, 4.3/5 rating
- Works with all major platforms

The headphones are premium audio-focused while the hub is a smart home
controller - different categories but both top-rated in their space.
```

---

## Key Concepts

### Iteration Control

Always set `max_iterations` to prevent runaway agents:

```python
while result.tool != "none" and iteration < self.max_iterations:
```

Without this, a confused agent could loop forever.

### Action History

Pass previous actions so the agent knows what it already did:

```python
actions_taken="\n\n---\n\n".join(actions)
```

This prevents repetitive tool calls and helps the agent track progress.

### Termination Signal

The agent signals completion by returning `tool: "none"`:

```python
tool: str = dspy.OutputField(desc="Next tool or 'none' if done")
```

---

## Common Issues

**Problem:** Agent keeps repeating the same tool
- **Solution:** Check that `actions_taken` is being passed correctly. The agent needs to see its history.

**Problem:** Agent never terminates
- **Solution:** Lower `max_iterations` or improve the followup signature to better recognize completion.

**Problem:** Tool execution errors
- **Solution:** Add try/catch in `_execute_tool` and return error messages as strings.

---

## Extending This Example

1. **Parallel tool execution** - Run multiple searches simultaneously
2. **User confirmation** - Pause before expensive operations
3. **Progress streaming** - Show intermediate results as they happen
4. **Conditional branching** - Different paths based on search results

---

## Conclusion

Sequential Agents extend Router Agents by adding a **decision loop**. Key takeaways:

- **Two signatures** - Initial and followup for different decision points
- **Action history** - Critical for avoiding repetition
- **Iteration limits** - Always set a maximum to prevent infinite loops
- **Clear termination** - "none" signals task completion

**Next:** [Tutorial 03 - Product Q&A](../03-product-qa/) to learn Naive RAG patterns.

---

## Resources

- [Full implementation code](./implementation.py)
- [Sequential Agents Guide](../../../docs/agentic_workflows_guide.md#pattern-2-sequential-multi-agent)
- [DSPy ChainOfThought](https://dspy.ai/)
