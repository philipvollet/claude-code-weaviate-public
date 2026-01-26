"""
Tutorial 05: Automated Ticket Routing with Query Agent
======================================================
Use Weaviate's built-in Query Agent for natural language ticket search.

Run: python implementation.py
"""

import os
import json
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from weaviate.agents.query import QueryAgent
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

# =============================================================================
# COLLECTION SETUP
# =============================================================================

def setup_collections(client):
    """Create Support collections if they don't exist."""

    # Support Tickets collection
    if not client.collections.exists("SupportTickets"):
        client.collections.create(
            name="SupportTickets",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="ticket_id", data_type=DataType.TEXT),
                Property(name="title", data_type=DataType.TEXT),
                Property(name="content", data_type=DataType.TEXT),
                Property(name="status", data_type=DataType.TEXT),
                Property(name="priority", data_type=DataType.TEXT),
                Property(name="category", data_type=DataType.TEXT),
                Property(name="customer_id", data_type=DataType.TEXT),
                Property(name="customer_name", data_type=DataType.TEXT),
                Property(name="created_at", data_type=DataType.DATE),
            ]
        )
        print("Created SupportTickets collection")

    # Knowledge Base collection
    if not client.collections.exists("KnowledgeBase"):
        client.collections.create(
            name="KnowledgeBase",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="article_id", data_type=DataType.TEXT),
                Property(name="title", data_type=DataType.TEXT),
                Property(name="content", data_type=DataType.TEXT),
                Property(name="category", data_type=DataType.TEXT),
            ]
        )
        print("Created KnowledgeBase collection")


def load_data(client):
    """Load support data from JSON file."""

    with open("../data.json") as f:
        data = json.load(f)

    # Load tickets
    tickets = client.collections.get("SupportTickets")
    if tickets.aggregate.over_all(total_count=True).total_count == 0:
        with tickets.batch.dynamic() as batch:
            for ticket in data["tickets"]:
                batch.add_object(properties=ticket)
        print(f"Loaded {len(data['tickets'])} tickets")

    # Load knowledge base
    kb = client.collections.get("KnowledgeBase")
    if kb.aggregate.over_all(total_count=True).total_count == 0:
        with kb.batch.dynamic() as batch:
            for article in data["knowledge_base"]:
                batch.add_object(properties=article)
        print(f"Loaded {len(data['knowledge_base'])} KB articles")

# =============================================================================
# SUPPORT DASHBOARD
# =============================================================================

class SupportDashboard:
    """Support ticket management using Query Agent."""

    def __init__(self, client):
        self.client = client
        self.agent = QueryAgent(
            client=client,
            collections=["SupportTickets", "KnowledgeBase"]
        )

    def search_tickets(self, query: str, limit: int = 5) -> list[dict]:
        """Search tickets with natural language."""
        try:
            results = self.agent.search(query)
            return [
                obj.properties
                for obj in results.objects[:limit]
                if 'ticket_id' in obj.properties  # Filter to tickets only
            ]
        except Exception as e:
            print(f"Search error: {e}")
            return []

    def get_urgent_tickets(self) -> list[dict]:
        """Find high priority open tickets."""
        return self.search_tickets(
            "high priority or critical tickets that are open or in progress"
        )

    def find_similar_tickets(self, description: str) -> list[dict]:
        """Find tickets similar to a description."""
        return self.search_tickets(description)

    def search_knowledge_base(self, query: str) -> list[dict]:
        """Search knowledge base articles."""
        try:
            results = self.agent.search(query)
            return [
                obj.properties
                for obj in results.objects
                if 'article_id' in obj.properties  # Filter to KB only
            ]
        except Exception as e:
            print(f"KB search error: {e}")
            return []

    def suggest_solution(self, ticket_description: str) -> str:
        """Get solution suggestion from knowledge base."""
        try:
            response = self.agent.ask(
                f"Based on the knowledge base articles, what is the best solution for this issue: {ticket_description}"
            )
            return response.answer if hasattr(response, 'answer') else str(response)
        except Exception as e:
            return f"Could not generate suggestion: {e}"

    def get_category_summary(self, category: str) -> str:
        """Summarize tickets in a category."""
        try:
            response = self.agent.ask(
                f"Summarize the {category} tickets - what are the common issues and patterns?"
            )
            return response.answer if hasattr(response, 'answer') else str(response)
        except Exception as e:
            return f"Could not generate summary: {e}"

    def route_ticket(self, ticket_content: str) -> dict:
        """Suggest routing for a new ticket based on content."""
        # Use KB to understand category
        kb_results = self.search_knowledge_base(ticket_content)

        if kb_results:
            suggested_category = kb_results[0].get('category', 'General')
        else:
            suggested_category = 'General'

        # Check for priority indicators
        priority = 'medium'
        urgent_words = ['urgent', 'critical', 'emergency', 'down', 'broken', 'cannot']
        if any(word in ticket_content.lower() for word in urgent_words):
            priority = 'high'

        return {
            'suggested_category': suggested_category,
            'suggested_priority': priority,
            'similar_tickets': self.find_similar_tickets(ticket_content)[:3],
            'relevant_kb_articles': kb_results[:2]
        }

# =============================================================================
# MAIN
# =============================================================================

def main():
    print("=" * 60)
    print("Tutorial 05: Automated Ticket Routing with Query Agent")
    print("=" * 60)

    # Connect
    print("\n1. Connecting to Weaviate...")
    client = get_client()

    # Setup
    print("2. Setting up collections...")
    setup_collections(client)
    load_data(client)

    # Create dashboard
    print("3. Initializing Support Dashboard with Query Agent...")
    dashboard = SupportDashboard(client)

    # Demo queries
    print("\n4. Demo: Support Operations\n")
    print("=" * 60)

    # Urgent tickets
    print("\n🚨 URGENT TICKETS:")
    urgent = dashboard.get_urgent_tickets()
    for t in urgent[:3]:
        print(f"  [{t.get('priority', 'N/A').upper()}] {t.get('title', 'No title')}")
        print(f"      Status: {t.get('status')} | Category: {t.get('category')}")

    # Search by issue type
    print("\n🔍 AUTHENTICATION ISSUES:")
    auth_tickets = dashboard.search_tickets("login password authentication issues")
    for t in auth_tickets[:3]:
        print(f"  - {t.get('title')}")

    # Knowledge base search
    print("\n📚 RELEVANT KB ARTICLES:")
    kb_articles = dashboard.search_knowledge_base("password reset")
    for a in kb_articles[:3]:
        print(f"  - {a.get('title')}")

    # Route a new ticket
    print("\n🎯 ROUTING NEW TICKET:")
    new_ticket = "I'm getting 429 rate limit errors on my API calls even though I haven't exceeded my quota"
    routing = dashboard.route_ticket(new_ticket)
    print(f"  Content: {new_ticket[:50]}...")
    print(f"  Suggested Category: {routing['suggested_category']}")
    print(f"  Suggested Priority: {routing['suggested_priority']}")
    if routing['similar_tickets']:
        print(f"  Similar ticket: {routing['similar_tickets'][0].get('title', 'N/A')}")

    # Solution suggestion
    print("\n💡 SOLUTION SUGGESTION:")
    solution = dashboard.suggest_solution("Customer cannot login after password reset")
    print(f"  {solution[:300]}...")

    # Interactive mode
    print("\n" + "=" * 60)
    print("5. Interactive Mode (type 'quit' to exit)")
    print("   Commands: search, urgent, kb, route, solve")

    while True:
        try:
            cmd = input("\n> ").strip().lower()

            if cmd in ['quit', 'exit', 'q']:
                break
            elif cmd == 'urgent':
                tickets = dashboard.get_urgent_tickets()
                for t in tickets:
                    print(f"  [{t.get('priority')}] {t.get('title')}")
            elif cmd.startswith('search '):
                query = cmd[7:]
                results = dashboard.search_tickets(query)
                for t in results:
                    print(f"  - {t.get('title')}")
            elif cmd.startswith('kb '):
                query = cmd[3:]
                articles = dashboard.search_knowledge_base(query)
                for a in articles:
                    print(f"  - {a.get('title')}")
            elif cmd.startswith('route '):
                content = cmd[6:]
                routing = dashboard.route_ticket(content)
                print(f"  Category: {routing['suggested_category']}")
                print(f"  Priority: {routing['suggested_priority']}")
            elif cmd.startswith('solve '):
                issue = cmd[6:]
                solution = dashboard.suggest_solution(issue)
                print(f"  {solution}")
            elif cmd == 'help':
                print("  search <query> - Search tickets")
                print("  urgent - Show urgent tickets")
                print("  kb <query> - Search knowledge base")
                print("  route <description> - Route a new ticket")
                print("  solve <issue> - Get solution suggestion")
            else:
                print("  Unknown command. Type 'help' for options.")

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"  Error: {e}")

    client.close()
    print("\n\nGoodbye! 👋")


if __name__ == "__main__":
    main()
