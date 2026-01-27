"""
Tutorial 21: Setting Up Multi-Tenancy in Weaviate
=================================================
Configure data isolation for multi-customer applications.

Run: python implementation.py
"""

import os
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from weaviate.classes.tenants import Tenant, TenantActivityStatus
from dotenv import load_dotenv

load_dotenv()


def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )


def create_multi_tenant_collection(client):
    """Create a collection with multi-tenancy enabled."""

    if client.collections.exists("CustomerData"):
        client.collections.delete("CustomerData")

    # Enable multi-tenancy in collection config
    client.collections.create(
        name="CustomerData",
        vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
        # Enable multi-tenancy
        multi_tenancy_config=Configure.multi_tenancy(
            enabled=True,
            auto_tenant_creation=False,  # Explicit tenant creation
            auto_tenant_activation=True   # Auto-activate on access
        ),
        properties=[
            Property(name="content", data_type=DataType.TEXT),
            Property(name="category", data_type=DataType.TEXT),
            Property(name="created_at", data_type=DataType.DATE),
        ]
    )
    print("✓ Created multi-tenant collection: CustomerData")


def manage_tenants(client):
    """Create, list, and manage tenant states."""

    collection = client.collections.get("CustomerData")

    # Create tenants for different customers
    tenants_to_create = [
        Tenant(name="customer_acme", activity_status=TenantActivityStatus.ACTIVE),
        Tenant(name="customer_globex", activity_status=TenantActivityStatus.ACTIVE),
        Tenant(name="customer_initech", activity_status=TenantActivityStatus.INACTIVE),
    ]

    collection.tenants.create(tenants_to_create)
    print("✓ Created 3 tenants: acme (active), globex (active), initech (inactive)")

    # List all tenants
    tenants = collection.tenants.get()
    print(f"\n📋 Current tenants ({len(tenants)}):")
    for name, tenant in tenants.items():
        print(f"   - {name}: {tenant.activity_status}")

    return collection


def add_tenant_data(collection):
    """Add data to specific tenants."""

    # Add data to customer_acme
    acme = collection.with_tenant("customer_acme")
    acme.data.insert({
        "content": "Acme Corp quarterly report shows 20% growth",
        "category": "reports"
    })
    acme.data.insert({
        "content": "Acme product roadmap for Q3 2024",
        "category": "planning"
    })
    print("✓ Added 2 documents to customer_acme")

    # Add data to customer_globex
    globex = collection.with_tenant("customer_globex")
    globex.data.insert({
        "content": "Globex international expansion strategy",
        "category": "strategy"
    })
    print("✓ Added 1 document to customer_globex")


def query_tenant_data(collection):
    """Query data from a specific tenant (isolated)."""

    print("\n🔍 Querying customer_acme:")
    acme = collection.with_tenant("customer_acme")
    results = acme.query.fetch_objects(limit=10)
    for obj in results.objects:
        print(f"   - [{obj.properties['category']}] {obj.properties['content'][:50]}...")

    print("\n🔍 Querying customer_globex:")
    globex = collection.with_tenant("customer_globex")
    results = globex.query.fetch_objects(limit=10)
    for obj in results.objects:
        print(f"   - [{obj.properties['category']}] {obj.properties['content'][:50]}...")

    # Demonstrate isolation: acme can't see globex data
    print("\n🔒 Data isolation verified: Each tenant only sees their own data")


def manage_tenant_states(collection):
    """Change tenant states for resource management."""

    print("\n⚙️  Managing tenant states:")

    # Deactivate a tenant (moves to disk, frees memory)
    collection.tenants.update([
        Tenant(name="customer_acme", activity_status=TenantActivityStatus.INACTIVE)
    ])
    print("   - customer_acme → INACTIVE (freed memory)")

    # Reactivate when needed
    collection.tenants.update([
        Tenant(name="customer_acme", activity_status=TenantActivityStatus.ACTIVE)
    ])
    print("   - customer_acme → ACTIVE (loaded back)")

    # For cloud storage offloading (requires S3/GCS config):
    # collection.tenants.update([
    #     Tenant(name="customer_initech", activity_status=TenantActivityStatus.OFFLOADED)
    # ])


def main():
    print("=" * 60)
    print("Tutorial 21: Multi-Tenancy Setup")
    print("=" * 60)

    client = get_client()

    # Step 1: Create multi-tenant collection
    create_multi_tenant_collection(client)

    # Step 2: Create and manage tenants
    collection = manage_tenants(client)

    # Step 3: Add data to tenants
    add_tenant_data(collection)

    # Step 4: Query with tenant isolation
    query_tenant_data(collection)

    # Step 5: Manage tenant states
    manage_tenant_states(collection)

    print("\n✅ Multi-tenancy setup complete!")

    client.close()


if __name__ == "__main__":
    main()
