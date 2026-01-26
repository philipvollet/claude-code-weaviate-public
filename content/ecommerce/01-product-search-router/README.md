# Tutorial 01: Smart Product Search with Router Agent

> Build an intelligent e-commerce assistant that routes queries to the right tool using Weaviate and DSPy

## What You'll Learn
- How the Router Agent pattern works
- Building tools for product search, inventory check, and reviews
- Using DSPy signatures for structured LLM outputs
- Connecting natural language queries to Weaviate operations

## Prerequisites
- Weaviate Cloud account ([sign up free](https://console.weaviate.cloud))
- Python 3.9+
- Anthropic API key (or OpenAI/Google)

## The Pattern: Router Agent

The Router Agent is the foundation of agentic systems. Instead of hardcoding logic, an LLM decides which tool to use based on the user's intent.

```
User Query → LLM Analyzes Intent → Selects Tool → Executes → Returns Result
```

This pattern shines when you have multiple data sources or operations. The LLM acts as an intelligent dispatcher, understanding natural language and routing to the appropriate backend function.

**When to use Router Agent:**
- Multiple distinct operations (search, lookup, calculate)
- User queries vary in intent
- You want natural language flexibility

## Architecture

```mermaid
flowchart TD
    A[User Query] --> B[Router Agent]
    B --> C{Tool Selection}
    C -->|Search Products| D[search_products]
    C -->|Check Stock| E[check_inventory]
    C -->|Get Reviews| F[get_reviews]
    C -->|Direct Answer| G[No Tool]
    D --> H[Weaviate Hybrid Search]
    E --> I[Weaviate Filter Query]
    F --> J[Weaviate Near Text]
    H --> K[Format Response]
    I --> K
    J --> K
    G --> K
    K --> L[Return to User]
```

## Implementation

### Step 1: Set Up Environment

```bash
pip install weaviate-client dspy python-dotenv anthropic
```

Create `.env` file:
```
WEAVIATE_URL=https://your-cluster.weaviate.network
WEAVIATE_API_KEY=your-weaviate-key
ANTHROPIC_API_KEY=your-anthropic-key
```

### Step 2: Connect to Weaviate

```python
import weaviate
from weaviate.classes.init import Auth
import os
from dotenv import load_dotenv

load_dotenv()

client = weaviate.connect_to_weaviate_cloud(
    cluster_url=os.getenv("WEAVIATE_URL"),
    auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
)
```

### Step 3: Create Product Collection

```python
from weaviate.classes.config import Configure, Property, DataType

client.collections.create(
    name="Products",
    vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
    properties=[
        Property(name="product_id", data_type=DataType.TEXT),
        Property(name="name", data_type=DataType.TEXT),
        Property(name="description", data_type=DataType.TEXT),
        Property(name="price", data_type=DataType.NUMBER),
        Property(name="category", data_type=DataType.TEXT),
        Property(name="brand", data_type=DataType.TEXT),
        Property(name="rating", data_type=DataType.NUMBER),
        Property(name="in_stock", data_type=DataType.BOOL),
    ]
)
```

### Step 4: Load Sample Data

```python
import json

with open("../data.json") as f:
    data = json.load(f)

products = client.collections.get("Products")
with products.batch.dynamic() as batch:
    for product in data["products"]:
        batch.add_object(properties=product)
```

### Step 5: Define Tools

```python
def search_products(query: str, limit: int = 5) -> str:
    """
    Search for products by name or description.
    Use this when the user wants to find products matching certain criteria.

    Args:
        query: Natural language search query
        limit: Maximum results to return
    """
    products = client.collections.get("Products")
    response = products.query.hybrid(query=query, limit=limit)

    results = []
    for obj in response.objects:
        p = obj.properties
        results.append(f"- {p['name']} (${p['price']}) - {p['brand']}")

    return "\n".join(results) if results else "No products found."


def check_inventory(product_name: str) -> str:
    """
    Check if a specific product is in stock.
    Use this when the user asks about availability or stock status.

    Args:
        product_name: Name of the product to check
    """
    products = client.collections.get("Products")
    response = products.query.hybrid(query=product_name, limit=1)

    if response.objects:
        p = response.objects[0].properties
        status = "IN STOCK" if p['in_stock'] else "OUT OF STOCK"
        return f"{p['name']} is {status}"
    return "Product not found."


def get_reviews(product_name: str) -> str:
    """
    Get rating information for a product.
    Use this when the user asks about reviews, ratings, or quality.

    Args:
        product_name: Name of the product
    """
    products = client.collections.get("Products")
    response = products.query.hybrid(query=product_name, limit=1)

    if response.objects:
        p = response.objects[0].properties
        return f"{p['name']}: {p['rating']}/5 stars ({p['review_count']} reviews)"
    return "Product not found."
```

### Step 6: Build the Router Agent

```python
import dspy

# Define the response structure
class AgentResponse(dspy.Signature):
    """Analyze the user's request and decide how to help them."""

    conversation_history: str = dspy.InputField(desc="Previous conversation")
    user_message: str = dspy.InputField(desc="Current user message")
    available_tools: str = dspy.InputField(desc="Tools that can be used")

    response: str = dspy.OutputField(desc="Response to show the user")
    tool: str = dspy.OutputField(desc="Tool to use, or 'none' if no tool needed")
    tool_input: str = dspy.OutputField(desc="Input for the tool, or empty if no tool")


class RouterAgent:
    def __init__(self, model: str = "claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")
        self.tools = {
            "search_products": search_products,
            "check_inventory": check_inventory,
            "get_reviews": get_reviews,
        }
        self.history = []

    def _get_tools_description(self) -> str:
        descriptions = []
        for name, func in self.tools.items():
            descriptions.append(f"- {name}: {func.__doc__.split(chr(10))[1].strip()}")
        return "\n".join(descriptions)

    def chat(self, message: str) -> str:
        # Get LLM decision
        agent = dspy.ChainOfThought(AgentResponse)
        result = agent(
            conversation_history=str(self.history[-5:]),
            user_message=message,
            available_tools=self._get_tools_description(),
            lm=self.model
        )

        # Execute tool if selected
        if result.tool != "none" and result.tool in self.tools:
            tool_result = self.tools[result.tool](result.tool_input)
            response = f"{result.response}\n\n{tool_result}"
        else:
            response = result.response

        # Update history
        self.history.append({"user": message, "assistant": response})

        return response
```

### Step 7: Test the Agent

```python
agent = RouterAgent()

# Test different query types
queries = [
    "I'm looking for wireless headphones",
    "Is the ProSound X500 in stock?",
    "What's the rating on the ChefPro Stand Mixer?",
    "What office equipment do you have under $100?",
]

for query in queries:
    print(f"User: {query}")
    print(f"Agent: {agent.chat(query)}")
    print("-" * 50)
```

**Expected Output:**
```
User: I'm looking for wireless headphones
Agent: I found some wireless headphone options for you:

- ProSound Wireless Headphones X500 ($249.99) - ProSound
- FitTrack Pro Smartwatch ($299.00) - FitTrack
--------------------------------------------------

User: Is the ProSound X500 in stock?
Agent: Let me check the availability for you.

ProSound Wireless Headphones X500 is IN STOCK
--------------------------------------------------
```

## Extending This Example

1. **Add more tools**: Price comparison, category browsing, deal finder
2. **Conversation context**: Use previous queries to refine recommendations
3. **Multi-turn refinement**: "Show me cheaper options" based on prior search
4. **Fallback handling**: When the user asks about things outside your data

## Key Takeaways

- **Tool docstrings matter**: The LLM uses these to understand when to use each tool
- **Keep tools focused**: Each tool should do one thing well
- **Return strings**: LLMs work with text, so format results clearly
- **History enables context**: Storing conversation enables follow-up queries

## Resources

- [Weaviate Hybrid Search](https://weaviate.io/developers/weaviate/search/hybrid)
- [DSPy Documentation](https://dspy.ai/)
- [Full implementation code](./implementation.py)

---

*Next tutorial: [Multi-Step Product Comparison](../02-product-comparison/) using Sequential Agent pattern*
