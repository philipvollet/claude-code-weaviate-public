# Tutorial 24: Performance Tuning in Weaviate

> Optimize query latency, throughput, and import speed

## What You'll Learn
- Query optimization techniques
- HNSW parameter tuning
- Batch import optimization
- Benchmarking your deployment

## Key Tuning Parameters

| Parameter | Affects | Trade-off |
|-----------|---------|-----------|
| ef | Query recall | Higher = better recall, slower queries |
| maxConnections | Index quality | Higher = better recall, more memory |
| efConstruction | Index quality | Higher = better index, slower imports |

---

*Full implementation in [implementation.py](./implementation.py)*
