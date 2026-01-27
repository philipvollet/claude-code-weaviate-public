# How to Monitor Weaviate in Production

> Set up health checks, metrics, and alerting for reliable vector search operations.

**Type:** Operations Guide | **Difficulty:** Beginner | **Time:** 20 minutes

---

## Useful Resources

| Resource | Description |
|----------|-------------|
| [Monitoring Docs](https://weaviate.io/developers/weaviate/configuration/monitoring) | Official monitoring configuration |
| [Cluster Endpoints](https://weaviate.io/developers/weaviate/api/rest#tag/well-known) | Health check API reference |
| [Best Practices](https://weaviate.io/developers/weaviate/best-practices) | Production recommendations |
| [Weaviate Cloud Console](https://console.weaviate.cloud/) | Built-in monitoring for cloud users |

---

## What You'll Learn

- How to check Weaviate cluster health
- Key metrics to monitor in production
- Setting up alerts for common issues
- Debugging performance problems
- Health check integration for orchestration

---

## Prerequisites

- Weaviate Cloud account or self-hosted instance
- Python 3.10+ (for examples)
- Basic understanding of monitoring concepts

---

## Health Check Endpoints

Weaviate provides standard health check endpoints for orchestration tools (Kubernetes, load balancers, etc.):

### Readiness Check

```bash
GET /v1/.well-known/ready
```

**Returns:**
- `200 OK` - Cluster is ready to accept requests
- `503 Service Unavailable` - Cluster is not ready

**Use for:** Kubernetes readiness probe, load balancer health checks

### Liveness Check

```bash
GET /v1/.well-known/live
```

**Returns:**
- `200 OK` - Cluster is alive
- `503 Service Unavailable` - Cluster is not responding

**Use for:** Kubernetes liveness probe, process monitoring

### Python Health Check

```python
import weaviate

client = weaviate.connect_to_weaviate_cloud(
    cluster_url="https://your-cluster.weaviate.network",
    auth_credentials=Auth.api_key("your-api-key")
)

# Basic health checks
is_ready = client.is_ready()  # True/False
is_live = client.is_live()    # True/False

# Get metadata
meta = client.get_meta()
print(f"Version: {meta['version']}")
print(f"Modules: {list(meta['modules'].keys())}")
```

---

## Key Metrics to Monitor

### Metric Priority Matrix

| Metric | Warning | Critical | Impact |
|--------|---------|----------|--------|
| Query latency (p95) | > 100ms | > 500ms | User experience |
| Memory usage | > 80% | > 90% | Stability |
| Disk usage | > 80% | > 90% | Data loss risk |
| Error rate | > 1% | > 5% | Reliability |
| Cluster ready | Any failure | 3+ failures | Availability |

### Getting Node Statistics

```python
# Get detailed node info
nodes = client.cluster.nodes(output="verbose")

for node in nodes:
    print(f"Node: {node.name}")
    print(f"  Status: {node.status}")
    print(f"  Version: {node.version}")
    print(f"  Shards: {len(node.shards) if node.shards else 0}")
```

### Getting Collection Statistics

```python
# Check object counts per collection
collections = client.collections.list_all()

for name in collections:
    collection = client.collections.get(name)
    count = collection.aggregate.over_all(total_count=True)
    print(f"{name}: {count.total_count:,} objects")
```

---

## Setting Up Monitoring

### For Weaviate Cloud

Weaviate Cloud includes built-in monitoring:
1. Log into [console.weaviate.cloud](https://console.weaviate.cloud/)
2. Select your cluster
3. View metrics dashboard (queries, latency, resource usage)

### For Self-Hosted (Prometheus)

Enable Prometheus metrics:

```yaml
# docker-compose.yml
services:
  weaviate:
    environment:
      PROMETHEUS_MONITORING_ENABLED: 'true'
```

Key Prometheus metrics:
- `weaviate_queries_total` - Total query count
- `weaviate_query_latency_seconds` - Query latency histogram
- `weaviate_objects_count` - Object count per collection
- `weaviate_batch_operations_total` - Batch operation count

### Grafana Dashboard

Import the official Weaviate dashboard or create one with these panels:
1. Query rate (queries/second)
2. Query latency (p50, p95, p99)
3. Object count by collection
4. Memory usage
5. Error rate

---

## Health Check Script

Create a reusable health check function:

```python
from datetime import datetime

def check_weaviate_health(client) -> dict:
    """Comprehensive health check."""

    health = {
        "timestamp": datetime.now().isoformat(),
        "status": "healthy",
        "checks": {}
    }

    # Check 1: Readiness
    try:
        health["checks"]["ready"] = client.is_ready()
    except Exception as e:
        health["checks"]["ready"] = False
        health["status"] = "unhealthy"

    # Check 2: Liveness
    try:
        health["checks"]["live"] = client.is_live()
    except Exception as e:
        health["checks"]["live"] = False
        health["status"] = "unhealthy"

    # Check 3: Can query
    try:
        collections = client.collections.list_all()
        health["checks"]["collections"] = len(collections)
    except Exception as e:
        health["checks"]["collections"] = 0
        health["status"] = "degraded"

    return health

# Usage
health = check_weaviate_health(client)
print(f"Status: {health['status']}")
```

---

## Alerting Setup

### Recommended Alerts

**Critical (page on-call):**
- Readiness check fails for > 1 minute
- Memory usage > 95%
- Disk usage > 95%
- Error rate > 10%

**Warning (notify team):**
- Query latency p95 > 200ms
- Memory usage > 80%
- Disk usage > 80%
- Error rate > 2%

### Example Alert Rules (Prometheus)

```yaml
groups:
  - name: weaviate
    rules:
      - alert: WeaviateNotReady
        expr: probe_success{job="weaviate-health"} == 0
        for: 1m
        labels:
          severity: critical

      - alert: WeaviateHighLatency
        expr: histogram_quantile(0.95, weaviate_query_latency_seconds) > 0.2
        for: 5m
        labels:
          severity: warning

      - alert: WeaviateHighMemory
        expr: weaviate_memory_usage_percent > 80
        for: 5m
        labels:
          severity: warning
```

---

## Debugging Checklist

When something goes wrong, follow this checklist:

### 1. Check Basic Health
```bash
curl https://your-cluster.weaviate.network/v1/.well-known/ready
# Should return 200
```

### 2. Check Node Status
```python
nodes = client.cluster.nodes(output="verbose")
for node in nodes:
    print(f"{node.name}: {node.status}")
```

### 3. Check Resource Usage
- Memory: Are you approaching limits?
- Disk: Is there space for new data?
- CPU: Are queries causing high load?

### 4. Check Query Performance
```python
import time

start = time.time()
results = collection.query.near_text(query="test", limit=10)
latency = (time.time() - start) * 1000
print(f"Query latency: {latency:.1f}ms")
```

### 5. Check Error Logs
- Look for OOM errors
- Connection timeouts
- Shard loading failures

---

## Common Issues & Solutions

**Problem:** Health check returns 503
- **Solution:** Wait for cluster to finish starting. Check if all shards are loaded.

**Problem:** High query latency
- **Solution:** Check ef parameter, verify client reuse, review query complexity.

**Problem:** Memory keeps growing
- **Solution:** Set GOMEMLIMIT, consider quantization, offload inactive tenants.

**Problem:** Disk filling up
- **Solution:** Enable compaction, clean up deleted objects, add storage.

---

## Kubernetes Integration

### Readiness Probe

```yaml
readinessProbe:
  httpGet:
    path: /v1/.well-known/ready
    port: 8080
  initialDelaySeconds: 10
  periodSeconds: 5
```

### Liveness Probe

```yaml
livenessProbe:
  httpGet:
    path: /v1/.well-known/live
    port: 8080
  initialDelaySeconds: 30
  periodSeconds: 10
```

---

## Best Practices Summary

1. **Monitor health endpoints** every 30 seconds
2. **Track query latency** p95 and p99
3. **Set up alerts** for critical thresholds
4. **Review metrics daily** for trends
5. **Test health checks** in staging before production
6. **Document runbooks** for common issues

---

## Next Steps

- [Tutorial 23: Memory Management](../23-memory-management/) - Optimize resource usage
- [Tutorial 24: Performance Tuning](../24-performance-tuning/) - Improve query performance

---

## Resources

- [Full implementation code](./implementation.py)
- [Monitoring Docs](https://weaviate.io/developers/weaviate/configuration/monitoring)
- [Weaviate Best Practices](https://weaviate.io/developers/weaviate/best-practices)
