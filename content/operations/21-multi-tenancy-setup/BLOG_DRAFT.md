# How to Set Up Multi-Tenancy in Weaviate

> Configure data isolation for SaaS applications serving multiple customers from a single Weaviate instance.

**Type:** Operations Guide | **Difficulty:** Intermediate | **Time:** 20 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Multi-Tenancy Operations](https://weaviate.io/developers/weaviate/manage-data/multi-tenancy) | Official multi-tenancy documentation |
| [Multi-Tenancy Architecture](https://weaviate.io/blog/weaviate-multi-tenancy-architecture-explained) | Deep dive into how MT works internally |
| [Multi-Tenancy at Scale](https://weaviate.io/blog/multi-tenancy-vector-search) | Handling millions of tenants |
| [Academy: Multi-Tenancy](https://weaviate.io/developers/academy/py/multitenancy) | Interactive learning module |

---

## What You'll Learn

- How to enable multi-tenancy on Weaviate collections
- Creating and managing tenants programmatically
- Understanding tenant states (ACTIVE, INACTIVE, OFFLOADED)
- Querying with proper tenant isolation
- Optimizing costs with tenant state management

---

## Prerequisites

- Python 3.10+
- Weaviate Cloud account or self-hosted instance
- Basic understanding of Weaviate collections

---

## The Problem

You're building a SaaS application where:
- Multiple customers store data in your system
- Each customer's data must be completely isolated
- You need efficient resource usage across all customers
- Some customers are active daily, others monthly

Creating separate Weaviate instances per customer is expensive and hard to manage. Multi-tenancy solves this by providing logical data isolation within a single cluster.

---

## How Multi-Tenancy Works

```mermaid
flowchart TD
    A[Weaviate Cluster] --> B[Multi-Tenant Collection]
    B --> C[Tenant: Customer A]
    B --> D[Tenant: Customer B]
    B --> E[Tenant: Customer C]
    C --> F[Shard A - Isolated Data]
    D --> G[Shard B - Isolated Data]
    E --> H[Shard C - Isolated Data]

    I[Query for Customer A] --> C
    C --> F
    F --> J[Only Customer A Results]
```

Each tenant gets its own shard. Queries to one tenant cannot access another tenant's data.

---

## Step-by-Step Implementation

### Step 1: Create a Multi-Tenant Collection

```python
import weaviate
from weaviate.classes.config import Configure, Property, DataType

client = weaviate.connect_to_weaviate_cloud(
    cluster_url="https://your-cluster.weaviate.network",
    auth_credentials=Auth.api_key("your-api-key")
)

# Create collection with multi-tenancy enabled
client.collections.create(
    name="CustomerData",
    vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
    multi_tenancy_config=Configure.multi_tenancy(
        enabled=True,
        auto_tenant_creation=False,   # Require explicit tenant creation
        auto_tenant_activation=True   # Auto-activate on first access
    ),
    properties=[
        Property(name="content", data_type=DataType.TEXT),
        Property(name="category", data_type=DataType.TEXT),
    ]
)
```

**Key settings:**
- `enabled=True` - Turns on multi-tenancy
- `auto_tenant_creation=False` - Prevents accidental tenant creation
- `auto_tenant_activation=True` - Lazy loading for efficiency

### Step 2: Create Tenants

```python
from weaviate.classes.tenants import Tenant, TenantActivityStatus

collection = client.collections.get("CustomerData")

# Create tenants with initial states
collection.tenants.create([
    Tenant(name="customer_acme", activity_status=TenantActivityStatus.ACTIVE),
    Tenant(name="customer_globex", activity_status=TenantActivityStatus.ACTIVE),
    Tenant(name="customer_initech", activity_status=TenantActivityStatus.INACTIVE),
])
```

**Tenant states:**
- `ACTIVE` - Loaded in memory, ready for queries
- `INACTIVE` - On disk, loads on first access
- `OFFLOADED` - In cloud storage (S3/GCS), lowest cost

### Step 3: Add Data to Tenants

```python
# Get tenant-specific collection reference
acme = collection.with_tenant("customer_acme")

# Insert data - only visible to this tenant
acme.data.insert({
    "content": "Acme Corp quarterly report",
    "category": "reports"
})

# Different tenant, completely isolated
globex = collection.with_tenant("customer_globex")
globex.data.insert({
    "content": "Globex expansion strategy",
    "category": "strategy"
})
```

### Step 4: Query with Tenant Isolation

```python
# Query only returns data from specified tenant
acme = collection.with_tenant("customer_acme")
results = acme.query.hybrid(query="quarterly report", limit=5)

# customer_acme CANNOT see customer_globex data
# This query returns nothing from globex
for obj in results.objects:
    print(obj.properties["content"])  # Only Acme data
```

### Step 5: Manage Tenant States for Cost Optimization

```python
# Deactivate inactive tenants to free memory
collection.tenants.update([
    Tenant(name="customer_initech", activity_status=TenantActivityStatus.INACTIVE)
])

# Offload rarely-used tenants to cloud storage
collection.tenants.update([
    Tenant(name="customer_old_customer", activity_status=TenantActivityStatus.OFFLOADED)
])

# Reactivate when needed
collection.tenants.update([
    Tenant(name="customer_initech", activity_status=TenantActivityStatus.ACTIVE)
])
```

---

## Example Output

```
✓ Created multi-tenant collection: CustomerData
✓ Created 3 tenants: acme (active), globex (active), initech (inactive)

📋 Current tenants (3):
   - customer_acme: ACTIVE
   - customer_globex: ACTIVE
   - customer_initech: INACTIVE

✓ Added 2 documents to customer_acme
✓ Added 1 document to customer_globex

🔍 Querying customer_acme:
   - [reports] Acme Corp quarterly report shows 20% growth...
   - [planning] Acme product roadmap for Q3 2024...

🔍 Querying customer_globex:
   - [strategy] Globex international expansion strategy...

🔒 Data isolation verified: Each tenant only sees their own data
```

---

## Best Practices

1. **Use explicit tenant creation** - Set `auto_tenant_creation=False` to prevent accidental tenants
2. **Lazy loading** - Keep `auto_tenant_activation=True` for efficient startup
3. **State management** - Move inactive tenants to INACTIVE or OFFLOADED
4. **Naming convention** - Use consistent tenant IDs (e.g., `customer_{uuid}`)
5. **Monitor tenant count** - Weaviate handles millions, but monitor resource usage

---

## Common Issues

**Problem:** "Tenant not found" error
- **Solution:** Create the tenant before inserting data, or enable `auto_tenant_creation`

**Problem:** High memory usage with many tenants
- **Solution:** Set inactive tenants to INACTIVE state. Only ACTIVE tenants use memory.

**Problem:** Slow queries after tenant reactivation
- **Solution:** First query after reactivation loads data. This is expected lazy loading behavior.

---

## Next Steps

- [Tutorial 22: Assessing Multi-Tenancy Needs](../22-multi-tenancy-assessment/) - Determine if MT is right for you
- [Tutorial 23: Memory Management](../23-memory-management/) - Optimize resource usage

---

## Resources

- [Full implementation code](./implementation.py)
- [Multi-Tenancy Docs](https://weaviate.io/developers/weaviate/manage-data/multi-tenancy)
- [Weaviate Best Practices](https://weaviate.io/developers/weaviate/best-practices)
