# Build a Smart E-Commerce Search Assistant with Router Agents

> Transform your product catalog into an intelligent shopping assistant that understands natural language queries and routes them to the right tools.

**Pattern:** Router Agent | **Difficulty:** Beginner | **Time:** 30 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Weaviate Hybrid Search](https://weaviate.io/developers/weaviate/search/hybrid) | Combining semantic and keyword search |
| [Building AI Agents](https://weaviate.io/blog/ai-agents) | Comprehensive guide to AI agent architectures |
| [DSPy Signatures](https://dspy.ai/) | Structured LLM outputs for tool selection |
| [Weaviate Python Client](https://weaviate.io/developers/weaviate/client-libraries/python) | Official Python client documentation |

---

## What You'll Learn

- How to build a Router Agent that selects tools based on user intent
- Creating search, inventory, and category browsing tools
- Using DSPy signatures for structured LLM outputs
- Connecting to Weaviate Cloud for vector-powered product search

---

## Prerequisites

- Python 3.10+
- [Weaviate Cloud account](https://console.weaviate.cloud/) (free tier works)
- Anthropic API key (or OpenAI/Google alternative)
- Basic Python knowledge

---

## The Problem

Imagine you're building an e-commerce site. Users ask questions in many different ways:

- "Show me wireless headphones" (search)
- "Is the ProSound X500 in stock?" (inventory check)
- "What's the rating on that mixer?" (review lookup)
- "Electronics under $100" (category browse with filter)

A traditional keyword search fails here. You need an intelligent agent that understands intent and routes queries to the right functionality.

---

## Architecture

```mermaid
flowchart LR
    A[User Query] --> B[Router Agent]
    B --> C{Analyze Intent}
    C -->|Search| D[search_products]
    C -->|Stock| E[check_inventory]
    C -->|Reviews| F[get_reviews]
    C -->|Browse| G[get_products_by_category]
    D --> H[Response]
    E --> H
    F --> H
    G --> H
```

The Router Agent analyzes each query and selects one tool to execute. This is simpler than sequential agents but perfect for single-intent queries.

---

## Step-by-Step Implementation

### Step 1: Set Up Your Environment

Create a new directory and install dependencies:

```bash
pip install weaviate-client dspy-ai python-dotenv
```

Create a `.env` file:

```bash
WEAVIATE_URL=https://your-cluster.weaviate.network
WEAVIATE_API_KEY=your-weaviate-key
ANTHROPIC_API_KEY=your-anthropic-key
```

### Step 2: Connect to Weaviate Cloud

```python
import os
import weaviate
from weaviate.classes.init import Auth
from dotenv import load_dotenv

load_dotenv()

def get_client():
    """Connect to Weaviate Cloud."""
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )

client = get_client()
print(f"Connected: {client.is_ready()}")  # Should print True
```

**Key point:** Always use environment variables for credentials, never hardcode them.

### Step 3: Create the Products Collection

```python
from weaviate.classes.config import Configure, Property, DataType

def setup_collection(client):
    """Create Products collection with text2vec vectorizer."""

    if client.collections.exists("Products"):
        return  # Already exists

    client.collections.create(
        name="Products",
        vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
        properties=[
            Property(name="name", data_type=DataType.TEXT),
            Property(name="description", data_type=DataType.TEXT),
            Property(name="price", data_type=DataType.NUMBER),
            Property(name="category", data_type=DataType.TEXT),
            Property(name="brand", data_type=DataType.TEXT),
            Property(name="rating", data_type=DataType.NUMBER),
            Property(name="review_count", data_type=DataType.INT),
            Property(name="in_stock", data_type=DataType.BOOL),
        ]
    )
```

**Key point:** `text2vec_weaviate()` automatically generates embeddings for text fields, enabling semantic search.

### Step 4: Define Your Tools

Tools are regular Python functions with clear docstrings (the LLM uses these to understand when to use each tool):

```python
_client = None  # Global reference for tools

def search_products(query: str, limit: int = 5) -> str:
    """
    Search for products by name or description.
    Use this when the user wants to find products matching certain criteria.
    """
    products = _client.collections.get("Products")
    response = products.query.hybrid(query=query, limit=int(limit))

    results = []
    for obj in response.objects:
        p = obj.properties
        stock = "In Stock" if p.get('in_stock') else "Out of Stock"
        results.append(f"- {p['name']} - ${p['price']:.2f} | {stock}")

    return "\n".join(results) if results else "No products found."


def check_inventory(product_name: str) -> str:
    """
    Check if a specific product is in stock.
    Use this when the user asks about availability.
    """
    products = _client.collections.get("Products")
    response = products.query.hybrid(query=product_name, limit=1)

    if response.objects:
        p = response.objects[0].properties
        if p.get('in_stock'):
            return f"{p['name']} is IN STOCK."
        return f"{p['name']} is OUT OF STOCK."
    return "Product not found."


def get_reviews(product_name: str) -> str:
    """
    Get rating and review information for a product.
    Use this when the user asks about reviews or ratings.
    """
    products = _client.collections.get("Products")
    response = products.query.hybrid(query=product_name, limit=1)

    if response.objects:
        p = response.objects[0].properties
        stars = "★" * int(p.get('rating', 0))
        return f"{p['name']}: {stars} ({p.get('review_count', 0)} reviews)"
    return "Product not found."


def get_products_by_category(category: str, max_price: float = None) -> str:
    """
    Browse products in a category, optionally filtered by price.
    Use this when the user wants to browse or find products under a budget.
    """
    from weaviate.classes.query import Filter

    products = _client.collections.get("Products")
    filters = Filter.by_property("category").equal(category)

    if max_price:
        filters = filters & Filter.by_property("price").less_or_equal(float(max_price))

    response = products.query.fetch_objects(filters=filters, limit=10)

    results = [f"- {obj.properties['name']} - ${obj.properties['price']:.2f}"
               for obj in response.objects]

    return "\n".join(results) if results else f"No products in {category}."
```

**Key point:** Each tool's docstring is critical - the LLM reads these to decide which tool to use.

### Step 5: Create the Router Agent Signature

```python
import dspy

class AgentResponse(dspy.Signature):
    """Analyze the user's shopping request and select the right tool."""

    conversation_history: str = dspy.InputField(desc="Previous conversation")
    user_message: str = dspy.InputField(desc="Current user message")
    available_tools: str = dspy.InputField(desc="Tools and descriptions")

    response: str = dspy.OutputField(desc="Friendly response to user")
    tool: str = dspy.OutputField(desc="Tool name or 'none'")
    tool_input: str = dspy.OutputField(desc="Input for selected tool")
```

**Key point:** DSPy signatures define structured input/output. The LLM will reliably return these fields.

### Step 6: Build the Router Agent Class

```python
class RouterAgent:
    def __init__(self, model: str = "claude-sonnet-4-5"):
        self.model = dspy.LM(f"anthropic/{model}")
        self.tools = {
            "search_products": search_products,
            "check_inventory": check_inventory,
            "get_reviews": get_reviews,
            "get_products_by_category": get_products_by_category,
        }
        self.history = []

    def _get_tools_description(self) -> str:
        """Format tool descriptions for the LLM."""
        return "\n".join(
            f"- {name}: {func.__doc__.strip().split(chr(10))[0]}"
            for name, func in self.tools.items()
        )

    def chat(self, message: str) -> str:
        """Process user message and return response."""

        # Get LLM decision
        agent = dspy.ChainOfThought(AgentResponse)
        result = agent(
            conversation_history=str(self.history[-5:]) if self.history else "None",
            user_message=message,
            available_tools=self._get_tools_description(),
            lm=self.model
        )

        # Execute selected tool
        tool_result = ""
        if result.tool and result.tool != "none" and result.tool in self.tools:
            tool_result = self.tools[result.tool](result.tool_input)

        # Build response
        response = f"{result.response}\n\n{tool_result}" if tool_result else result.response

        # Save to history
        self.history.append({"user": message, "assistant": response})

        return response
```

### Step 7: Test Your Agent

```python
def main():
    global _client

    _client = get_client()
    setup_collection(_client)
    # Load your product data here...

    agent = RouterAgent()

    # Test queries
    queries = [
        "I'm looking for wireless headphones",
        "Is the ProSound X500 in stock?",
        "What's the rating on the ChefPro Mixer?",
        "Show me electronics under $100",
    ]

    for query in queries:
        print(f"\nUser: {query}")
        response = agent.chat(query)
        print(f"Agent: {response}")

    _client.close()

if __name__ == "__main__":
    main()
```

---

## Example Output

```
User: I'm looking for wireless headphones

Agent: I'll search for wireless headphones for you.

- ProSound Wireless X500 - $249.99 | In Stock
- BeatMax Pro Headphones - $179.99 | In Stock
- AudioPure ANC Buds - $129.00 | Out of Stock

User: Is the ProSound X500 in stock?

Agent: Let me check the availability for you.

ProSound Wireless X500 is IN STOCK.
```

---

## Common Issues

**Problem:** "No products found" for every search
- **Solution:** Verify data was loaded. Check `products.aggregate.over_all(total_count=True)`.

**Problem:** Agent always selects the same tool
- **Solution:** Review your tool docstrings. Make them distinct and clear about when to use each.

**Problem:** Connection errors
- **Solution:** Verify your `.env` file has correct `WEAVIATE_URL` and `WEAVIATE_API_KEY`.

---

## Extending This Example

1. **Add price comparison tool** - Compare prices across brands
2. **Add recommendation tool** - "Products similar to X"
3. **Add multi-turn refinement** - "Show me only the ones in stock"

---

## Conclusion

You've built a Router Agent that intelligently handles different types of e-commerce queries. The key concepts:

- **Tools with clear docstrings** enable the LLM to select correctly
- **DSPy signatures** ensure structured, reliable outputs
- **Hybrid search** combines semantic and keyword matching

**Next:** [Tutorial 02 - Multi-Step Product Comparison](../02-product-comparison/) to learn how to chain multiple tools together.

---

## Resources

- [Full implementation code](./implementation.py)
- [Weaviate Hybrid Search Docs](https://weaviate.io/developers/weaviate/search/hybrid)
- [DSPy Documentation](https://dspy.ai/)
