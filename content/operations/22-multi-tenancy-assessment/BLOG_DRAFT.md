# How Do I Know If I Need Multi-Tenancy?

> A decision framework to determine if Weaviate multi-tenancy is right for your application.

**Type:** Operations Guide | **Difficulty:** Beginner | **Time:** 10 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Multi-Tenancy Overview](https://weaviate.io/developers/weaviate/concepts/data#multi-tenancy) | Conceptual overview of MT |
| [When to Use Multi-Tenancy](https://weaviate.io/developers/weaviate/best-practices) | Best practices guide |
| [MT Architecture Deep Dive](https://weaviate.io/blog/weaviate-multi-tenancy-architecture-explained) | How MT works under the hood |
| [Scaling Considerations](https://weaviate.io/blog/scaling-and-weaviate) | Scaling strategies |

---

## What You'll Learn

- Clear criteria for when multi-tenancy makes sense
- Alternative approaches and their trade-offs
- A decision matrix for your specific use case
- Common scenarios with recommendations

---

## The Quick Answer

**Use multi-tenancy if ALL of these are true:**

1. ✅ You serve **multiple customers** (10+) from one application
2. ✅ Each customer's data must be **isolated** from others
3. ✅ All customers have the **same data schema**
4. ✅ You want **cost-efficient** scaling

**Don't use multi-tenancy if:**

- ❌ You have a single customer with different data types → Use separate collections
- ❌ Each customer needs different schemas → Use separate collections
- ❌ You have < 5 customers → Separate collections may be simpler

---

## Decision Matrix

| Your Situation | Recommendation | Why |
|----------------|----------------|-----|
| SaaS with 100+ customers, same schema | **Multi-tenancy** | Efficient, isolated, scalable |
| 5 enterprise clients, different needs | **Separate collections** | Flexibility per client |
| Single app, multiple data types | **Multiple collections** | Different schemas |
| Startup, might pivot | **Single collection + filters** | Simplicity first |
| Regulated industry, audit trails | **Multi-tenancy** | Built-in isolation |

---

## Scenario Deep Dives

### Scenario 1: SaaS Platform ✅ Use Multi-Tenancy

**Situation:** You're building a document search SaaS. Each customer uploads their own documents.

```
Customers: 150 companies
Schema: Same for all (documents with title, content, metadata)
Isolation: Required (customers can't see each other's data)
Growth: Expecting 500+ customers
```

**Why MT works:**
- One collection, 150 tenants
- Automatic data isolation
- Inactive customers can be offloaded
- Easy to add new customers

### Scenario 2: Small Agency ❌ Don't Use Multi-Tenancy

**Situation:** You're an agency with 5 clients, each with unique requirements.

```
Customers: 5 clients
Schema: Different per client (one needs products, another needs articles)
Isolation: Nice to have, not critical
Growth: Stable
```

**Why not MT:**
- Different schemas = different collections anyway
- Only 5 clients, easy to manage separately
- More flexibility per client

### Scenario 3: Enterprise Department Search ⚠️ Maybe

**Situation:** Large company wants search across departments.

```
Customers: 1 company, 20 departments
Schema: Same (internal documents)
Isolation: Preferred but not strict
Growth: Stable
```

**Options:**
- **Multi-tenancy**: If departments truly need isolation
- **Single collection + filters**: If data can be shared with access control elsewhere

---

## Assessment Checklist

Score your situation (add points for each "Yes"):

| Question | Points |
|----------|--------|
| Do you have 10+ customers/tenants? | +20 |
| Is data isolation a hard requirement? | +25 |
| Do all customers share the same schema? | +20 |
| Will some customers be inactive for periods? | +15 |
| Do you have compliance/audit requirements? | +10 |
| Do you expect high growth (100+ tenants)? | +15 |

**Scoring:**
- **60+ points**: Multi-tenancy is a great fit
- **30-59 points**: Consider multi-tenancy, evaluate alternatives
- **< 30 points**: Simpler approaches may work better

---

## Architecture Comparison

### Multi-Tenancy
```
┌─────────────────────────────────────┐
│         Weaviate Cluster            │
│  ┌─────────────────────────────┐    │
│  │   Multi-Tenant Collection   │    │
│  │  ┌───┐ ┌───┐ ┌───┐ ┌───┐   │    │
│  │  │ A │ │ B │ │ C │ │...│   │    │
│  │  └───┘ └───┘ └───┘ └───┘   │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘

✓ One schema to manage
✓ Automatic isolation
✓ Efficient resource use
✓ Easy tenant lifecycle
```

### Separate Collections
```
┌─────────────────────────────────────┐
│         Weaviate Cluster            │
│  ┌─────────┐ ┌─────────┐           │
│  │ Coll_A  │ │ Coll_B  │  ...      │
│  └─────────┘ └─────────┘           │
└─────────────────────────────────────┘

✓ Different schemas possible
✓ Independent configuration
✗ More overhead per collection
✗ More management burden
```

### Single Collection + Filters
```
┌─────────────────────────────────────┐
│         Weaviate Cluster            │
│  ┌─────────────────────────────┐    │
│  │      Single Collection      │    │
│  │  [customer_id filter field] │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘

✓ Simplest approach
✓ Cross-customer queries possible
✗ No built-in isolation
✗ All data in one shard
```

---

## Common Questions

**Q: Can I migrate to multi-tenancy later?**
A: Yes, but it requires data migration. Better to decide early if you expect growth.

**Q: What's the tenant limit?**
A: Weaviate supports millions of tenants. The practical limit depends on your resources.

**Q: Does multi-tenancy affect query performance?**
A: No, queries are scoped to a single tenant's shard. Often faster than filtering a large collection.

**Q: Can one user access multiple tenants?**
A: Yes, your application controls access. Make multiple queries with different tenant contexts.

---

## Try the Assessment Tool

Run the interactive assessment:

```bash
python implementation.py --interactive
```

Or see example scenarios:

```bash
python implementation.py
```

---

## Next Steps

- **Chose MT?** → [Tutorial 21: Setting Up Multi-Tenancy](../21-multi-tenancy-setup/)
- **Need optimization?** → [Tutorial 23: Memory Management](../23-memory-management/)
- **Scaling questions?** → [Tutorial 24: Performance Tuning](../24-performance-tuning/)

---

## Resources

- [Full assessment tool](./implementation.py)
- [Weaviate Best Practices](https://weaviate.io/developers/weaviate/best-practices)
- [Multi-Tenancy Docs](https://weaviate.io/developers/weaviate/manage-data/multi-tenancy)
