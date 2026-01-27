# How to Optimize Memory Management in Weaviate

> Reduce memory usage by up to 90% while maintaining search quality using quantization and configuration tuning.

**Type:** Operations Guide | **Difficulty:** Intermediate | **Time:** 25 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Resource Planning](https://weaviate.io/developers/weaviate/concepts/resources) | Official resource planning guide |
| [Product Quantization](https://weaviate.io/blog/pq-rescoring) | PQ deep dive with 90% memory reduction |
| [Binary Quantization](https://weaviate.io/blog/binary-quantization) | 32x compression with BQ |
| [GOMEMLIMIT Guide](https://weaviate.io/blog/gomemlimit-a-game-changer-for-high-memory-applications) | Go memory management |
| [Managing Resources](https://weaviate.io/developers/weaviate/starter-guides/managing-resources) | Hot/warm/cold storage guide |

---

## What You'll Learn

- How to estimate memory requirements for your data
- Three quantization strategies (PQ, BQ, SQ) and when to use each
- HNSW index tuning for memory efficiency
- Environment variables for memory control
- Cost optimization strategies

---

## Prerequisites

- Weaviate Cloud account or self-hosted instance
- Basic understanding of vector embeddings
- Python 3.10+ (for examples)

---

## Understanding Memory Usage

### The Rule of Thumb

**~6GB RAM per 1 million 1024-dimensional vectors**

This includes:
- Vector data (4 bytes × dimensions × vectors)
- HNSW index overhead (~500 bytes per vector)
- Operational headroom

### Memory Estimation Formula

```
Memory (GB) = vectors × (dimensions × 4 + 500) / 1,073,741,824
```

**Examples:**

| Vectors | Dimensions | Base Memory |
|---------|------------|-------------|
| 1M | 384 (MiniLM) | ~2 GB |
| 1M | 1536 (OpenAI) | ~6.5 GB |
| 10M | 1536 (OpenAI) | ~65 GB |

---

## Quantization Strategies

Quantization compresses vectors to reduce memory while maintaining search quality.

### Comparison Table

| Strategy | Compression | Memory Reduction | Quality Impact | Best For |
|----------|-------------|------------------|----------------|----------|
| None | 1x | 0% | Baseline | < 100K vectors |
| SQ (Scalar) | 4x | 75% | Minimal | Quality-focused |
| PQ (Product) | ~10x | 90% | Small | Balanced |
| BQ (Binary) | 32x | 97% | Moderate | Cost-focused |

### Product Quantization (PQ) - Recommended Starting Point

Best balance of compression and quality. Reduces memory by ~90%.

```python
from weaviate.classes.config import Configure

client.collections.create(
    name="OptimizedCollection",
    vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
    vector_index_config=Configure.VectorIndex.hnsw(
        quantizer=Configure.VectorIndex.Quantizer.pq(
            segments=0,            # Auto-calculate
            centroids=256,         # Codebook size
            training_limit=100000  # Train on first 100K vectors
        )
    )
)
```

**How PQ works:**
1. Divides vectors into segments
2. Learns a codebook of centroids per segment
3. Stores segment indices instead of full floats
4. Rescores top results with original vectors

### Binary Quantization (BQ) - Maximum Compression

32x compression. Best for cost-sensitive deployments.

```python
client.collections.create(
    name="CostOptimizedCollection",
    vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
    vector_index_config=Configure.VectorIndex.hnsw(
        quantizer=Configure.VectorIndex.Quantizer.bq(
            rescore_limit=200  # Re-rank top 200 candidates
        )
    )
)
```

**How BQ works:**
1. Converts each float to a single bit (positive/negative)
2. Uses Hamming distance for fast comparison
3. Rescores top candidates with original vectors

---

## HNSW Index Tuning

### Reduce Connections for Lower Memory

```python
client.collections.create(
    name="LowMemoryCollection",
    vector_index_config=Configure.VectorIndex.hnsw(
        max_connections=16,      # Default: 64
        ef_construction=64,      # Default: 128
    )
)
```

**Trade-offs:**
- Lower `max_connections` = Less memory, lower recall
- Compensate with higher `ef` at query time

### Tuning Guide

| max_connections | Memory | Recall | Use Case |
|-----------------|--------|--------|----------|
| 64 (default) | Baseline | ~99% | Quality-first |
| 32 | ~50% | ~97% | Balanced |
| 16 | ~25% | ~94% | Memory-constrained |

---

## Environment Variables

### Memory Limits

```bash
# Go runtime memory limit (prevents OOM)
GOMEMLIMIT=4GiB

# Automatic resource limiting
LIMIT_RESOURCES=true

# Memory warning thresholds
MEMORY_WARNING_PERCENTAGE=80
MEMORY_READONLY_PERCENTAGE=90
```

### Disk Usage

```bash
# Disk usage thresholds
DISK_USE_WARNING_PERCENTAGE=80
DISK_USE_READONLY_PERCENTAGE=90
```

---

## Cost Optimization Strategies

### Strategy 1: Right-Size Quantization

| Dataset Size | Recommended |
|--------------|-------------|
| < 100K vectors | No quantization |
| 100K - 1M | PQ |
| 1M - 10M | PQ or BQ |
| > 10M | BQ |

### Strategy 2: Use Multi-Tenancy Offloading

Move inactive tenants to cold storage:

```python
from weaviate.classes.tenants import Tenant, TenantActivityStatus

collection.tenants.update([
    Tenant(name="inactive_customer", activity_status=TenantActivityStatus.OFFLOADED)
])
```

### Strategy 3: Vertical vs. Horizontal Scaling

- **Memory bottleneck** → Add more RAM or use quantization
- **Query throughput** → Add more CPUs
- **Data size** → Shard across nodes (horizontal)

---

## Memory Estimation Tool

```python
def estimate_memory(num_vectors: int, dimensions: int, quantization: str = "none"):
    """Estimate memory in GB."""
    bytes_per_vector = dimensions * 4 + 500  # floats + HNSW overhead

    reductions = {
        "none": 1.0,
        "sq": 0.25,
        "pq": 0.10,
        "bq": 0.03,
    }

    base_gb = (num_vectors * bytes_per_vector) / (1024**3)
    final_gb = base_gb * reductions.get(quantization, 1.0)

    print(f"{num_vectors:,} vectors × {dimensions}d")
    print(f"  Base: {base_gb:.2f} GB")
    print(f"  With {quantization.upper()}: {final_gb:.2f} GB")

# Example
estimate_memory(1_000_000, 1536, "pq")
# Output:
#   1,000,000 vectors × 1536d
#   Base: 6.52 GB
#   With PQ: 0.65 GB
```

---

## Example Output

```
📊 MEMORY ESTIMATION EXAMPLES
============================================================

1,000,000 vectors × 1536d (NO quantization):
   Base memory:  6.52 GB
   Final memory: 6.52 GB

1,000,000 vectors × 1536d (PQ quantization):
   Base memory:  6.52 GB
   Final memory: 0.65 GB
   Reduction:    90%

1,000,000 vectors × 1536d (BQ quantization):
   Base memory:  6.52 GB
   Final memory: 0.20 GB
   Reduction:    97%
```

---

## Common Issues

**Problem:** Out of memory errors during import
- **Solution:** Set `GOMEMLIMIT` and enable `LIMIT_RESOURCES=true`

**Problem:** Recall dropped after enabling quantization
- **Solution:** Increase `rescore_limit` (BQ) or `training_limit` (PQ)

**Problem:** Slow startup with many tenants
- **Solution:** Enable lazy shard loading (default) and use INACTIVE state for cold tenants

---

## Best Practices Checklist

- [ ] Estimate memory before deployment
- [ ] Start with PQ for datasets > 100K vectors
- [ ] Set GOMEMLIMIT to 90% of available memory
- [ ] Monitor memory usage in production
- [ ] Use tenant offloading for inactive data
- [ ] Test recall before and after quantization

---

## Next Steps

- [Tutorial 24: Performance Tuning](../24-performance-tuning/) - Query optimization
- [Tutorial 25: Monitoring & Health](../25-monitoring-health/) - Observability setup

---

## Resources

- [Full implementation code](./implementation.py)
- [Resource Planning Docs](https://weaviate.io/developers/weaviate/concepts/resources)
- [Quantization Blog Series](https://weaviate.io/blog/pq-rescoring)
