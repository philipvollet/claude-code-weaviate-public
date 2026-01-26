# Tutorial 02: Multi-Step Product Comparison Pipeline

> Build a sequential agent that compares products through multiple tool executions

## What You'll Learn
- How Sequential Multi-Agent pattern works
- Chaining multiple tool calls for complex tasks
- Managing iteration limits and termination conditions
- Building a product comparison workflow

## Prerequisites
- Completed Tutorial 01 or have Weaviate Cloud setup
- Python 3.9+
- Anthropic API key

## The Pattern: Sequential Multi-Agent

Unlike the Router Agent which executes one tool per query, the Sequential Agent can execute multiple tools in sequence to complete a complex task.

```
User Query → Agent Decides → Tool 1 → Analyze → Tool 2 → Analyze → ... → Final Response
```

**When to use Sequential Agent:**
- Tasks requiring multiple steps (research, comparison, aggregation)
- Information gathering from multiple sources
- Workflows with dependencies between steps

## Architecture

```mermaid
flowchart TD
    A[User: Compare laptops] --> B[Agent]
    B --> C{Need more info?}
    C -->|Yes| D[Select Tool]
    D --> E[search_products]
    E --> F[Process Results]
    F --> C
    C -->|Yes| G[get_details]
    G --> H[Process Results]
    H --> C
    C -->|Yes| I[compare_prices]
    I --> J[Process Results]
    J --> C
    C -->|No| K[Final Comparison]
    K --> L[Return to User]
```

## Implementation

### Step 1: Define Sequential Signatures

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

### Step 2: Define Comparison Tools

```python
def search_products(query: str, limit: int = 5) -> str:
    """Search for products matching a query."""
    products = client.collections.get("Products")
    response = products.query.hybrid(query=query, limit=int(limit))

    results = []
    for obj in response.objects:
        p = obj.properties
        results.append(f"- {p['name']} | ${p['price']} | {p['rating']}/5")
    return "\n".join(results) if results else "No products found"


def get_product_details(product_name: str) -> str:
    """Get detailed information about a specific product."""
    products = client.collections.get("Products")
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
    """Compare two products side by side."""
    products = client.collections.get("Products")

    p1 = products.query.hybrid(query=product1, limit=1)
    p2 = products.query.hybrid(query=product2, limit=1)

    if not p1.objects or not p2.objects:
        return "Could not find both products"

    a, b = p1.objects[0].properties, p2.objects[0].properties

    return (
        f"COMPARISON\n"
        f"{'='*50}\n"
        f"{'Feature':<20} | {a['name'][:15]:<15} | {b['name'][:15]:<15}\n"
        f"{'-'*50}\n"
        f"{'Price':<20} | ${a['price']:<14.2f} | ${b['price']:<14.2f}\n"
        f"{'Rating':<20} | {a['rating']:<15} | {b['rating']:<15}\n"
        f"{'Reviews':<20} | {a['review_count']:<15} | {b['review_count']:<15}\n"
        f"{'In Stock':<20} | {'Yes' if a['in_stock'] else 'No':<15} | {'Yes' if b['in_stock'] else 'No':<15}\n"
    )
```

### Step 3: Build Sequential Agent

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
        if tool_name in self.tools:
            try:
                return self.tools[tool_name](tool_input)
            except Exception as e:
                return f"Error: {e}"
        return "Unknown tool"

    def chat(self, message: str) -> str:
        tools_desc = "\n".join(
            f"- {name}: {func.__doc__}"
            for name, func in self.tools.items()
        )

        # Initial response
        agent = dspy.ChainOfThought(AgentResponse)
        result = agent(
            user_message=message,
            available_tools=tools_desc,
            lm=self.model
        )

        actions = []
        iteration = 0

        # Sequential loop
        while result.tool != "none" and iteration < self.max_iterations:
            # Execute tool
            tool_result = self._execute_tool(result.tool, result.tool_input)
            actions.append(f"Tool: {result.tool}\nInput: {result.tool_input}\nResult:\n{tool_result}")

            # Decide next step
            followup = dspy.ChainOfThought(AgentFollowup)
            result = followup(
                original_request=message,
                actions_taken="\n\n".join(actions),
                available_tools=tools_desc,
                lm=self.model
            )

            iteration += 1

        return result.response
```

### Step 4: Test Comparison Workflow

```python
agent = SequentialAgent()

# Complex comparison request
response = agent.chat(
    "I need to compare wireless headphones. Find the top options, "
    "get details on the best two, and give me a comparison."
)
print(response)
```

## Example Output

```
User: Compare the best headphones and smart speakers for me

Agent thinking: I need to:
1. Search for headphones
2. Search for smart speakers
3. Get details on top options
4. Compare them

[Executes search_products("wireless headphones")]
[Executes search_products("smart speakers")]
[Executes get_product_details("ProSound X500")]
[Executes compare_products("ProSound X500", "SmartHome Hub")]

Final Response:
Based on my research, here's what I found:

**Top Headphones:** ProSound Wireless X500 - $249.99, 4.7/5 rating
- Excellent noise cancellation and 40hr battery

**Top Smart Home:** SmartHome Hub Pro - $129.00, 4.3/5 rating
- Works with all major platforms

COMPARISON:
The headphones are premium audio focused while the hub
is a smart home controller - different use cases but both
highly rated in their categories.
```

## Key Concepts

### Iteration Control
Always set `max_iterations` to prevent infinite loops:
```python
while result.tool != "none" and iteration < self.max_iterations:
```

### Action History
Pass previous actions to help the agent avoid repetition:
```python
actions_taken="\n\n".join(actions)
```

### Termination Signals
The agent signals completion by returning `tool: "none"`:
```python
tool: str = dspy.OutputField(desc="Next tool or 'none' if done")
```

## Extending This Example

1. **Parallel tool execution**: Search multiple categories simultaneously
2. **Conditional branching**: Different paths based on results
3. **User confirmation**: Pause and ask before expensive operations
4. **Progress updates**: Stream intermediate results to user

## Resources

- [Sequential Agents Guide](../../../docs/agentic_workflows_guide.md#pattern-2-sequential-multi-agent)
- [DSPy Chain of Thought](https://dspy.ai/)

---

*Next: [Product Q&A Assistant](../03-product-qa/) using Naive RAG*
