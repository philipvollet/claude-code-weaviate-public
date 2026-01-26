"""
Tutorial 01: Smart Product Search with Router Agent
====================================================
An e-commerce assistant that routes queries to the right tool.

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
    """Connect to Weaviate Cloud."""
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )

# =============================================================================
# COLLECTION SETUP
# =============================================================================

def setup_collection(client):
    """Create Products collection if it doesn't exist."""

    if client.collections.exists("Products"):
        print("Products collection already exists")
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
    print("Created Products collection")

def load_data(client):
    """Load product data from JSON file."""

    with open("../data.json") as f:
        data = json.load(f)

    products = client.collections.get("Products")

    # Check if data already loaded
    count = products.aggregate.over_all(total_count=True)
    if count.total_count > 0:
        print(f"Data already loaded ({count.total_count} products)")
        return

    with products.batch.dynamic() as batch:
        for product in data["products"]:
            # Remove 'features' list as it's not in schema
            product_data = {k: v for k, v in product.items() if k != "features"}
            batch.add_object(properties=product_data)

    print(f"Loaded {len(data['products'])} products")

# =============================================================================
# TOOLS
# =============================================================================

# Global client reference for tools
_client = None

def search_products(query: str, limit: int = 5) -> str:
    """
    Search for products by name or description.
    Use this when the user wants to find products matching certain criteria.

    Args:
        query: Natural language search query
        limit: Maximum results to return

    Returns:
        Formatted list of matching products
    """
    products = _client.collections.get("Products")
    response = products.query.hybrid(query=query, limit=int(limit))

    results = []
    for obj in response.objects:
        p = obj.properties
        stock = "In Stock" if p.get('in_stock') else "Out of Stock"
        results.append(
            f"- **{p['name']}** - ${p['price']:.2f}\n"
            f"  Brand: {p['brand']} | Rating: {p['rating']}/5 | {stock}"
        )

    return "\n".join(results) if results else "No products found matching your search."


def check_inventory(product_name: str) -> str:
    """
    Check if a specific product is in stock.
    Use this when the user asks about availability or stock status.

    Args:
        product_name: Name or description of the product to check

    Returns:
        Stock status message
    """
    products = _client.collections.get("Products")
    response = products.query.hybrid(query=product_name, limit=1)

    if response.objects:
        p = response.objects[0].properties
        if p.get('in_stock'):
            return f"**{p['name']}** is currently IN STOCK and available for purchase."
        else:
            return f"**{p['name']}** is currently OUT OF STOCK. Check back soon!"

    return "I couldn't find that product in our catalog."


def get_reviews(product_name: str) -> str:
    """
    Get rating and review information for a product.
    Use this when the user asks about reviews, ratings, or product quality.

    Args:
        product_name: Name of the product to look up

    Returns:
        Rating and review count information
    """
    products = _client.collections.get("Products")
    response = products.query.hybrid(query=product_name, limit=1)

    if response.objects:
        p = response.objects[0].properties
        rating = p.get('rating', 0)
        count = p.get('review_count', 0)

        # Generate star display
        stars = "★" * int(rating) + "☆" * (5 - int(rating))

        return (
            f"**{p['name']}**\n"
            f"Rating: {stars} {rating}/5\n"
            f"Based on {count:,} customer reviews"
        )

    return "I couldn't find reviews for that product."


def get_products_by_category(category: str, max_price: float = None) -> str:
    """
    Browse products in a specific category, optionally filtered by price.
    Use this when the user wants to browse a category or find products under a budget.

    Args:
        category: Product category (Electronics, Home & Kitchen, Sports, Office, Beauty, Baby)
        max_price: Optional maximum price filter

    Returns:
        List of products in category
    """
    from weaviate.classes.query import Filter

    products = _client.collections.get("Products")

    # Build filter
    filters = Filter.by_property("category").equal(category)
    if max_price:
        filters = filters & Filter.by_property("price").less_or_equal(float(max_price))

    response = products.query.fetch_objects(filters=filters, limit=10)

    results = []
    for obj in response.objects:
        p = obj.properties
        results.append(f"- {p['name']} - ${p['price']:.2f} ({p['brand']})")

    if results:
        return f"Products in {category}:\n" + "\n".join(results)
    return f"No products found in {category}" + (f" under ${max_price}" if max_price else "")

# =============================================================================
# ROUTER AGENT
# =============================================================================

class AgentResponse(dspy.Signature):
    """Analyze the user's shopping request and decide how to help them."""

    conversation_history: str = dspy.InputField(desc="Previous conversation turns")
    user_message: str = dspy.InputField(desc="The user's current message")
    available_tools: str = dspy.InputField(desc="Available tools and their descriptions")

    response: str = dspy.OutputField(desc="Friendly response to the user")
    tool: str = dspy.OutputField(desc="Tool name to use, or 'none' if no tool needed")
    tool_input: str = dspy.OutputField(desc="Input for the selected tool")


class RouterAgent:
    """E-commerce assistant that routes queries to appropriate tools."""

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
        descriptions = []
        for name, func in self.tools.items():
            doc = func.__doc__ or "No description"
            first_line = doc.strip().split('\n')[0]
            descriptions.append(f"- {name}: {first_line}")
        return "\n".join(descriptions)

    def chat(self, message: str) -> str:
        """Process a user message and return a response."""

        # Get LLM decision
        agent = dspy.ChainOfThought(AgentResponse)
        result = agent(
            conversation_history=str(self.history[-5:]) if self.history else "No previous conversation",
            user_message=message,
            available_tools=self._get_tools_description(),
            lm=self.model
        )

        # Execute tool if selected
        tool_result = ""
        if result.tool and result.tool != "none" and result.tool in self.tools:
            try:
                tool_result = self.tools[result.tool](result.tool_input)
            except Exception as e:
                tool_result = f"Error executing tool: {e}"

        # Combine response with tool result
        if tool_result:
            response = f"{result.response}\n\n{tool_result}"
        else:
            response = result.response

        # Update conversation history
        self.history.append({
            "user": message,
            "assistant": response,
            "tool_used": result.tool if result.tool != "none" else None
        })

        return response

# =============================================================================
# MAIN
# =============================================================================

def main():
    global _client

    print("=" * 60)
    print("Tutorial 01: Smart Product Search with Router Agent")
    print("=" * 60)

    # Connect to Weaviate
    print("\n1. Connecting to Weaviate...")
    _client = get_client()
    print("   Connected!")

    # Setup collection and load data
    print("\n2. Setting up collection...")
    setup_collection(_client)
    load_data(_client)

    # Create agent
    print("\n3. Initializing Router Agent...")
    agent = RouterAgent()
    print("   Agent ready!")

    # Test queries
    print("\n4. Testing with sample queries...\n")
    print("-" * 60)

    test_queries = [
        "I'm looking for wireless headphones with good battery life",
        "Is the ProSound X500 in stock?",
        "What's the rating on the ChefPro Stand Mixer?",
        "Show me office equipment under $100",
        "What electronics do you have?",
    ]

    for query in test_queries:
        print(f"\n🛒 User: {query}")
        response = agent.chat(query)
        print(f"\n🤖 Agent: {response}")
        print("-" * 60)

    # Interactive mode
    print("\n5. Interactive mode (type 'quit' to exit)")
    print("-" * 60)

    while True:
        try:
            user_input = input("\n🛒 You: ").strip()
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
            if not user_input:
                continue

            response = agent.chat(user_input)
            print(f"\n🤖 Agent: {response}")
        except KeyboardInterrupt:
            break

    # Cleanup
    _client.close()
    print("\n\nGoodbye! 👋")


if __name__ == "__main__":
    main()
