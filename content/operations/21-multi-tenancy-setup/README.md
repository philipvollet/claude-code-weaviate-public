# Tutorial 21: Setting Up Multi-Tenancy in Weaviate

> Configure data isolation for multi-customer SaaS applications

## What You'll Learn
- Enabling multi-tenancy on collections
- Creating and managing tenants
- Tenant state management (ACTIVE, INACTIVE, OFFLOADED)
- Cross-tenant data isolation

## When to Use Multi-Tenancy

Multi-tenancy is ideal when:
- You serve multiple customers from one Weaviate instance
- Each customer's data must be isolated
- You need per-tenant scaling and resource management

## Key Concepts

### Tenant States
- **ACTIVE**: Loaded in memory, ready for queries
- **INACTIVE**: On disk, quickly loadable
- **OFFLOADED**: In cloud storage, lowest cost

### Benefits
- Strong data isolation between tenants
- More efficient than separate collections per customer
- Dynamic resource management based on usage

---

*Full implementation in [implementation.py](./implementation.py)*
