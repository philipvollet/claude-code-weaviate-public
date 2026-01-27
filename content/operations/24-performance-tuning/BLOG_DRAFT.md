# How to Tune Weaviate for Maximum Performance

> Optimize query latency, import speed, and throughput with HNSW parameter tuning and best practices.

**Type:** Operations Guide | **Difficulty:** Intermediate | **Time:** 30 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [HNSW Configuration](https://weaviate.io/developers/weaviate/config-refs/schema/vector-index#hnsw-index-parameters) | Complete HNSW parameter reference |
| [Best Practices](https://weaviate.io/developers/weaviate/best-practices) | Official performance recommendations |
| [Scaling Weaviate](https://weaviate.io/blog/scaling-and-weaviate) | Horizontal and vertical scaling guide |
| [Cost-Performance Optimization](https://weaviate.io/cost-performance-optimization) | Balancing cost and performance |

---

## What You'll Learn

- How to tune HNSW parameters for your use case
- Query optimization techniques
- Batch import performance optimization
- Client connection best practices
- Benchmarking your deployment

---

## Prerequisites

- Weaviate Cloud account or self-hosted instance
- Python 3.10+
- Basic understanding of HNSW indexes

---

## Understanding HNSW Parameters

HNSW (Hierarchical Navigable Small World) is Weaviate's vector index. Three parameters control the recall-performance trade-off:

### Parameter Overview

| Parameter | When Used | Effect |
|-----------|-----------|--------|
| `ef` | Query time | Controls search breadth |
| `efConstruction` | Import time | Controls index quality |
| `maxConnections` | Both | Controls graph connectivity |

### The Trade-offs

```
Higher ef          → Better recall, slower queries
Higher efConstruction → Better index quality, slower imports
Higher maxConnections → Better recall, more memory
```

---

## Performance Profiles

### Profile 1: Balanced (Default)
Best for most applications.

```python
vector_index_config=Configure.VectorIndex.hnsw(
    ef=100,
    ef_construction=128,
    max_connections=64,
)
```

**Characteristics:**
- Query latency: ~10-50ms
- Recall: ~98%
- Memory: Baseline

### Profile 2: High Recall
For applications where accuracy is critical.

```python
vector_index_config=Configure.VectorIndex.hnsw(
    ef=256,
    ef_construction=256,
    max_connections=128,
)
```

**Characteristics:**
- Query latency: ~30-100ms
- Recall: ~99.5%
- Memory: ~2x baseline

### Profile 3: Low Latency
For real-time applications requiring fast responses.

```python
vector_index_config=Configure.VectorIndex.hnsw(
    ef=50,
    ef_construction=64,
    max_connections=32,
)
```

**Characteristics:**
- Query latency: ~5-20ms
- Recall: ~95%
- Memory: ~0.5x baseline

### Profile 4: Fast Import
For bulk data loading scenarios.

```python
vector_index_config=Configure.VectorIndex.hnsw(
    ef=100,
    ef_construction=64,  # Lower for faster imports
    max_connections=32,
)
```

---

## Query Optimization

### 1. Use Filters to Reduce Search Space

```python
# Slower: Search all vectors then filter
results = collection.query.near_text(
    query="search term",
    limit=10
)

# Faster: Pre-filter reduces search space
from weaviate.classes.query import Filter

results = collection.query.near_text(
    query="search term",
    filters=Filter.by_property("category").equal("electronics"),
    limit=10
)
```

### 2. Limit Results Appropriately

```python
# Only request what you need
results = collection.query.near_text(
    query="search term",
    limit=10,  # Not 1000
    return_properties=["title", "description"]  # Not all properties
)
```

### 3. Use Dynamic ef

Automatically adjusts ef based on limit:

```python
vector_index_config=Configure.VectorIndex.hnsw(
    dynamic_ef_min=50,
    dynamic_ef_max=500,
    dynamic_ef_factor=8,
)
# ef = max(dynamic_ef_min, limit * dynamic_ef_factor)
```

### 4. Use Hybrid Search Wisely

```python
# Hybrid combines vector + keyword
results = collection.query.hybrid(
    query="search term",
    alpha=0.5,  # 0=keyword only, 1=vector only
    limit=10
)
```

---

## Import Optimization

### Use Dynamic Batching

```python
# Auto-adjusts batch size based on throughput
with collection.batch.dynamic() as batch:
    for item in data:
        batch.add_object(properties=item)
```

### Skip Vectorization for Pre-Computed Vectors

```python
# If you already have vectors, skip embedding
with collection.batch.dynamic() as batch:
    for item in data:
        batch.add_object(
            properties={"content": item["content"]},
            vector=item["embedding"]  # Pre-computed
        )
```

### Monitor Import Progress

```python
def on_batch_complete(results):
    print(f"Imported batch: {len(results)} objects")

with collection.batch.dynamic() as batch:
    batch.on_complete = on_batch_complete
    for item in data:
        batch.add_object(properties=item)
```

---

## Client Best Practices

### Reuse Client Connections

```python
# BAD: New client per request
def search_bad(query):
    client = weaviate.connect_to_weaviate_cloud(...)
    results = client.collections.get("MyCollection").query.near_text(query=query)
    client.close()
    return results

# GOOD: Reuse client
client = weaviate.connect_to_weaviate_cloud(...)
collection = client.collections.get("MyCollection")

def search_good(query):
    return collection.query.near_text(query=query)
```

**Impact:** Client creation has ~100-500ms overhead. Reusing is critical for performance.

### Use Connection Pooling in Production

```python
# For web applications, maintain a client pool
from contextlib import contextmanager

_client = None

def get_client():
    global _client
    if _client is None:
        _client = weaviate.connect_to_weaviate_cloud(...)
    return _client
```

---

## Benchmarking Your Deployment

### Query Latency Test

```python
import time

def benchmark_queries(collection, queries, num_iterations=100):
    # Warm-up
    for q in queries[:5]:
        collection.query.near_text(query=q, limit=10)

    # Benchmark
    start = time.time()
    for i in range(num_iterations):
        q = queries[i % len(queries)]
        collection.query.near_text(query=q, limit=10)

    elapsed = time.time() - start
    avg_latency_ms = (elapsed / num_iterations) * 1000
    qps = num_iterations / elapsed

    print(f"Avg latency: {avg_latency_ms:.1f}ms")
    print(f"Throughput: {qps:.1f} QPS")
```

### Import Speed Test

```python
def benchmark_import(collection, data):
    start = time.time()

    with collection.batch.dynamic() as batch:
        for item in data:
            batch.add_object(properties=item)

    elapsed = time.time() - start
    rate = len(data) / elapsed

    print(f"Import rate: {rate:.0f} objects/sec")
```

---

## Tuning Decision Tree

```
Start Here
    │
    ├─ Query latency too high?
    │   ├─ Yes → Decrease ef, add filters, check client reuse
    │   └─ No → Continue
    │
    ├─ Recall not good enough?
    │   ├─ Yes → Increase ef, check efConstruction
    │   └─ No → Continue
    │
    ├─ Imports too slow?
    │   ├─ Yes → Decrease efConstruction, use batch.dynamic()
    │   └─ No → Continue
    │
    └─ Memory too high?
        ├─ Yes → Decrease maxConnections, use quantization
        └─ No → You're optimized! ✓
```

---

## Common Issues

**Problem:** High query latency spikes
- **Solution:** Check if garbage collection is causing pauses. Set `GOMEMLIMIT` appropriately.

**Problem:** Import speed degrades over time
- **Solution:** This is expected as index grows. Consider sharding for very large datasets.

**Problem:** Inconsistent query times
- **Solution:** Ensure client reuse, check for cold start effects, use connection pooling.

---

## Recommended Settings by Use Case

| Use Case | ef | efConstruction | maxConnections |
|----------|----|----|----------------|
| Real-time search | 50-100 | 64-128 | 32-64 |
| Analytics/batch | 200-500 | 256 | 64-128 |
| RAG applications | 100-200 | 128 | 64 |
| Cost-optimized | 50 | 64 | 16-32 |

---

## Next Steps

- [Tutorial 23: Memory Management](../23-memory-management/) - Reduce memory usage
- [Tutorial 25: Monitoring & Health](../25-monitoring-health/) - Track performance metrics

---

## Resources

- [Full implementation code](./implementation.py)
- [HNSW Configuration Docs](https://weaviate.io/developers/weaviate/config-refs/schema/vector-index)
- [Weaviate Best Practices](https://weaviate.io/developers/weaviate/best-practices)
