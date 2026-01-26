"""
Tutorial 02: Multi-Step Product Comparison Pipeline
===================================================
A sequential agent that compares products through multiple tool executions.

Run: python implementation.py
"""

import os
import json
import dspy
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from dotenv import load_dotenv

load_dotenv()

# =============================================================================
# WEAVIATE CONNECTION
# =============================================================================

def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )

# Global client
_client = None

# =============================================================================
# COLLECTION SETUP
# =============================================================================

def setup_collection(client):
    """Create Products collection if needed."""
    if client.collections.exists("Products"):
        return

    client.collections.create(
        name="Products",
        vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
        properties=[
            Property(name="product_id", data_type=DataType.TEXT),
            Property(name="name", data_type=DataType.TEXT),
            Property(name="description", data_type=DataType.TEXT),
            Property(name="price", data_type=DataType.NUMBER),
            Property(name="category", data_type=DataType.TEXT),
            Property(name="subcategory", data_type=DataType.TEXT),
            Property(name="brand", data_type=DataType.TEXT),
            Property(name="rating", data_type=DataType.NUMBER),
            Property(name="review_count", data_type=DataType.INT),
            Property(name="in_stock", data_type=DataType.BOOL),
        ]
    )

def load_data(client):
    """Load product data."""
    with open("../data.json") as f:
        data = json.load(f)

    products = client.collections.get("Products")
    if products.aggregate.over_all(total_count=True).total_count > 0:
        return

    with products.batch.dynamic() as batch:
        for product in data["products"]:
            product_data = {k: v for k, v in product.items() if k != "features"}
            batch.add_object(properties=product_data)

# =============================================================================
# TOOLS
# =============================================================================

def search_products(query: str, limit: int = 5) -> str:
    """
    Search for products matching a query.
    Use to find products by name, category, or description.
    """
    products = _client.collections.get("Products")
    response = products.query.hybrid(query=query, limit=int(limit))

    results = []
    for obj in response.objects:
        p = obj.properties
        results.append(
            f"- {p['name']} | ${p['price']:.2f} | {p['rating']}/5 stars | {p['brand']}"
        )

    return "\n".join(results) if results else "No products found"


def get_product_details(product_name: str) -> str:
    """
    Get detailed information about a specific product.
    Use when you need full specs for a particular item.
    """
    products = _client.collections.get("Products")
    response = products.query.hybrid(query=product_name, limit=1)

    if response.objects:
        p = response.objects[0].properties
        return (
            f"📦 PRODUCT DETAILS\n"
            f"{'='*40}\n"
            f"Name: {p['name']}\n"
            f"Brand: {p['brand']}\n"
            f"Price: ${p['price']:.2f}\n"
            f"Category: {p['category']} > {p.get('subcategory', 'N/A')}\n"
            f"Rating: {'★' * int(p['rating'])}{'☆' * (5-int(p['rating']))} {p['rating']}/5\n"
            f"Reviews: {p.get('review_count', 0):,} customer reviews\n"
            f"Stock: {'✓ In Stock' if p.get('in_stock') else '✗ Out of Stock'}\n"
            f"{'='*40}\n"
            f"Description: {p['description']}"
        )
    return "Product not found"


def compare_products(product_names: str) -> str:
    """
    Compare two products side by side.
    Input should be two product names separated by ' vs '.
    Example: 'ProSound X500 vs TechView Monitor'
    """
    parts = product_names.split(" vs ")
    if len(parts) != 2:
        return "Please provide two products separated by ' vs '"

    products = _client.collections.get("Products")

    p1_result = products.query.hybrid(query=parts[0].strip(), limit=1)
    p2_result = products.query.hybrid(query=parts[1].strip(), limit=1)

    if not p1_result.objects or not p2_result.objects:
        return "Could not find both products"

    p1 = p1_result.objects[0].properties
    p2 = p2_result.objects[0].properties

    # Truncate names for table formatting
    n1 = p1['name'][:18]
    n2 = p2['name'][:18]

    comparison = f"""
📊 PRODUCT COMPARISON
{'='*60}
{'Feature':<15} | {n1:<18} | {n2:<18}
{'-'*60}
{'Price':<15} | ${p1['price']:<17.2f} | ${p2['price']:<17.2f}
{'Rating':<15} | {p1['rating']:<18} | {p2['rating']:<18}
{'Reviews':<15} | {p1.get('review_count', 0):<18,} | {p2.get('review_count', 0):<18,}
{'Brand':<15} | {p1['brand']:<18} | {p2['brand']:<18}
{'In Stock':<15} | {'Yes' if p1.get('in_stock') else 'No':<18} | {'Yes' if p2.get('in_stock') else 'No':<18}
{'='*60}
"""

    # Add recommendation
    if p1['rating'] > p2['rating'] and p1['price'] <= p2['price']:
        comparison += f"\n💡 Recommendation: {p1['name']} - better rating at same or lower price"
    elif p2['rating'] > p1['rating'] and p2['price'] <= p1['price']:
        comparison += f"\n💡 Recommendation: {p2['name']} - better rating at same or lower price"
    elif p1['price'] < p2['price']:
        comparison += f"\n💡 Budget pick: {p1['name']} is ${p2['price'] - p1['price']:.2f} cheaper"
    else:
        comparison += f"\n💡 Budget pick: {p2['name']} is ${p1['price'] - p2['price']:.2f} cheaper"

    return comparison


def get_category_summary(category: str) -> str:
    """
    Get summary statistics for a product category.
    Use to understand pricing and ratings in a category.
    """
    from weaviate.classes.query import Filter
    from weaviate.classes.aggregate import GroupByAggregate

    products = _client.collections.get("Products")

    response = products.query.fetch_objects(
        filters=Filter.by_property("category").equal(category),
        limit=100
    )

    if not response.objects:
        return f"No products found in {category}"

    prices = [obj.properties['price'] for obj in response.objects]
    ratings = [obj.properties['rating'] for obj in response.objects]

    return (
        f"📈 {category} Category Summary\n"
        f"{'='*40}\n"
        f"Products: {len(response.objects)}\n"
        f"Price Range: ${min(prices):.2f} - ${max(prices):.2f}\n"
        f"Average Price: ${sum(prices)/len(prices):.2f}\n"
        f"Rating Range: {min(ratings)} - {max(ratings)}\n"
        f"Average Rating: {sum(ratings)/len(ratings):.1f}/5"
    )

# =============================================================================
# SEQUENTIAL AGENT
# =============================================================================

class AgentResponse(dspy.Signature):
    """Analyze the user's request and plan the first step."""

    user_message: str = dspy.InputField(desc="What the user wants")
    available_tools: str = dspy.InputField(desc="Tools you can use")

    thinking: str = dspy.OutputField(desc="Your step-by-step plan")
    response: str = dspy.OutputField(desc="Initial response to user")
    tool: str = dspy.OutputField(desc="First tool to use, or 'none' if you can answer directly")
    tool_input: str = dspy.OutputField(desc="Input for the tool")


class AgentFollowup(dspy.Signature):
    """Decide the next action after reviewing tool results."""

    original_request: str = dspy.InputField(desc="The user's original question")
    actions_taken: str = dspy.InputField(desc="Tools used and their results so far")
    available_tools: str = dspy.InputField(desc="Tools you can still use")

    thinking: str = dspy.OutputField(desc="What else is needed to fully answer?")
    response: str = dspy.OutputField(desc="Updated response incorporating new information")
    tool: str = dspy.OutputField(desc="Next tool to use, or 'none' if task is complete")
    tool_input: str = dspy.OutputField(desc="Input for the next tool")


class SequentialAgent:
    """Agent that executes multiple tools in sequence."""

    def __init__(self, model: str = "claude-sonnet-4-5", max_iterations: int = 5):
        self.model = dspy.LM(f"anthropic/{model}")
        self.max_iterations = max_iterations
        self.tools = {
            "search_products": search_products,
            "get_product_details": get_product_details,
            "compare_products": compare_products,
            "get_category_summary": get_category_summary,
        }

    def _get_tools_description(self) -> str:
        descriptions = []
        for name, func in self.tools.items():
            doc = func.__doc__ or "No description"
            descriptions.append(f"- {name}: {doc.strip()}")
        return "\n".join(descriptions)

    def _execute_tool(self, tool_name: str, tool_input: str) -> str:
        if tool_name not in self.tools:
            return f"Unknown tool: {tool_name}"
        try:
            return self.tools[tool_name](tool_input)
        except Exception as e:
            return f"Error executing {tool_name}: {e}"

    def chat(self, message: str) -> str:
        """Process user message through sequential tool execution."""

        tools_desc = self._get_tools_description()

        # Initial response
        print(f"  🤔 Analyzing request...")
        agent = dspy.ChainOfThought(AgentResponse)
        result = agent(
            user_message=message,
            available_tools=tools_desc,
            lm=self.model
        )

        actions = []
        iteration = 0

        # Sequential execution loop
        while result.tool and result.tool != "none" and iteration < self.max_iterations:
            print(f"  🔧 Step {iteration + 1}: {result.tool}({result.tool_input})")

            # Execute the tool
            tool_result = self._execute_tool(result.tool, result.tool_input)
            actions.append({
                "tool": result.tool,
                "input": result.tool_input,
                "result": tool_result
            })

            # Format actions for context
            actions_str = "\n\n".join([
                f"Step {i+1}: {a['tool']}({a['input']})\nResult:\n{a['result']}"
                for i, a in enumerate(actions)
            ])

            # Decide next step
            followup = dspy.ChainOfThought(AgentFollowup)
            result = followup(
                original_request=message,
                actions_taken=actions_str,
                available_tools=tools_desc,
                lm=self.model
            )

            iteration += 1

        print(f"  ✅ Completed in {iteration} step(s)")
        return result.response

# =============================================================================
# MAIN
# =============================================================================

def main():
    global _client

    print("=" * 60)
    print("Tutorial 02: Multi-Step Product Comparison Pipeline")
    print("=" * 60)

    # Connect
    print("\n1. Connecting to Weaviate...")
    _client = get_client()

    # Setup
    print("2. Setting up data...")
    setup_collection(_client)
    load_data(_client)

    # Create agent
    print("3. Initializing Sequential Agent...")
    agent = SequentialAgent(max_iterations=5)

    # Test queries
    print("\n4. Testing sequential workflows...\n")
    print("-" * 60)

    test_queries = [
        "Compare the best headphones and the best coffee machine",
        "What are the top-rated products in Electronics? Give me details on the best one.",
        "I need a home office setup under $700. What monitor and chair would you recommend?",
    ]

    for query in test_queries:
        print(f"\n🛒 User: {query}\n")
        response = agent.chat(query)
        print(f"\n🤖 Agent:\n{response}")
        print("\n" + "-" * 60)

    # Interactive mode
    print("\n5. Interactive mode (type 'quit' to exit)")

    while True:
        try:
            user_input = input("\n🛒 You: ").strip()
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
            if not user_input:
                continue

            response = agent.chat(user_input)
            print(f"\n🤖 Agent:\n{response}")
        except KeyboardInterrupt:
            break

    _client.close()
    print("\n\nGoodbye! 👋")


if __name__ == "__main__":
    main()
