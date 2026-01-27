"""
Tutorial 25: Monitoring & Health Checks in Weaviate
==================================================
Set up observability for production deployments.

Run: python implementation.py
"""

import os
import time
from datetime import datetime
import weaviate
from weaviate.classes.init import Auth
from dotenv import load_dotenv

load_dotenv()


def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )


def check_health(client) -> dict:
    """
    Perform comprehensive health checks.

    Returns a health status dictionary.
    """

    health = {
        "timestamp": datetime.now().isoformat(),
        "checks": {},
        "overall": "healthy"
    }

    # Check 1: Basic connectivity
    try:
        is_ready = client.is_ready()
        health["checks"]["ready"] = {
            "status": "pass" if is_ready else "fail",
            "message": "Cluster is ready" if is_ready else "Cluster not ready"
        }
    except Exception as e:
        health["checks"]["ready"] = {"status": "fail", "message": str(e)}
        health["overall"] = "unhealthy"

    # Check 2: Live check
    try:
        is_live = client.is_live()
        health["checks"]["live"] = {
            "status": "pass" if is_live else "fail",
            "message": "Cluster is live" if is_live else "Cluster not responding"
        }
    except Exception as e:
        health["checks"]["live"] = {"status": "fail", "message": str(e)}
        health["overall"] = "unhealthy"

    # Check 3: Get cluster metadata
    try:
        meta = client.get_meta()
        health["checks"]["meta"] = {
            "status": "pass",
            "version": meta.get("version", "unknown"),
            "modules": list(meta.get("modules", {}).keys())
        }
    except Exception as e:
        health["checks"]["meta"] = {"status": "fail", "message": str(e)}

    return health


def get_node_stats(client) -> dict:
    """Get detailed node statistics."""

    try:
        nodes = client.cluster.nodes(output="verbose")

        stats = {
            "node_count": len(nodes),
            "nodes": []
        }

        for node in nodes:
            node_info = {
                "name": node.name,
                "status": node.status,
                "version": node.version,
                "shards": len(node.shards) if node.shards else 0,
            }

            # Add shard details if available
            if node.shards:
                total_objects = sum(s.object_count for s in node.shards if s.object_count)
                node_info["total_objects"] = total_objects

            stats["nodes"].append(node_info)

        return stats

    except Exception as e:
        return {"error": str(e)}


def get_collection_stats(client) -> dict:
    """Get statistics for all collections."""

    stats = {"collections": []}

    try:
        collections = client.collections.list_all()

        for name in collections:
            collection = client.collections.get(name)
            count = collection.aggregate.over_all(total_count=True)

            stats["collections"].append({
                "name": name,
                "object_count": count.total_count
            })

    except Exception as e:
        stats["error"] = str(e)

    return stats


def monitor_query_performance(client, collection_name: str, query: str, iterations: int = 10):
    """Monitor query performance over multiple iterations."""

    if not client.collections.exists(collection_name):
        return {"error": f"Collection {collection_name} not found"}

    collection = client.collections.get(collection_name)
    latencies = []

    for _ in range(iterations):
        start = time.time()
        try:
            collection.query.near_text(query=query, limit=10)
            latency = (time.time() - start) * 1000  # ms
            latencies.append(latency)
        except Exception as e:
            return {"error": str(e)}

    return {
        "iterations": iterations,
        "avg_latency_ms": sum(latencies) / len(latencies),
        "min_latency_ms": min(latencies),
        "max_latency_ms": max(latencies),
        "p95_latency_ms": sorted(latencies)[int(len(latencies) * 0.95)] if len(latencies) > 1 else latencies[0]
    }


def print_health_report(health: dict):
    """Pretty print health check results."""

    print("\n" + "=" * 60)
    print("HEALTH CHECK REPORT")
    print("=" * 60)
    print(f"Timestamp: {health['timestamp']}")
    print(f"Overall Status: {'✅ HEALTHY' if health['overall'] == 'healthy' else '❌ UNHEALTHY'}")

    print("\nChecks:")
    for check_name, result in health["checks"].items():
        status_icon = "✓" if result.get("status") == "pass" else "✗"
        print(f"  {status_icon} {check_name}: {result.get('message', result.get('status'))}")

        if check_name == "meta" and result.get("status") == "pass":
            print(f"      Version: {result.get('version')}")
            print(f"      Modules: {', '.join(result.get('modules', []))}")


def print_node_stats(stats: dict):
    """Pretty print node statistics."""

    print("\n" + "=" * 60)
    print("NODE STATISTICS")
    print("=" * 60)

    if "error" in stats:
        print(f"Error: {stats['error']}")
        return

    print(f"Total Nodes: {stats['node_count']}")

    for node in stats["nodes"]:
        print(f"\n  📦 {node['name']}")
        print(f"     Status: {node['status']}")
        print(f"     Version: {node['version']}")
        print(f"     Shards: {node['shards']}")
        if "total_objects" in node:
            print(f"     Objects: {node['total_objects']:,}")


def print_collection_stats(stats: dict):
    """Pretty print collection statistics."""

    print("\n" + "=" * 60)
    print("COLLECTION STATISTICS")
    print("=" * 60)

    if "error" in stats:
        print(f"Error: {stats['error']}")
        return

    if not stats["collections"]:
        print("No collections found")
        return

    total_objects = 0
    for coll in stats["collections"]:
        count = coll["object_count"] or 0
        total_objects += count
        print(f"  📊 {coll['name']}: {count:,} objects")

    print(f"\n  Total: {total_objects:,} objects across {len(stats['collections'])} collections")


def show_monitoring_guide():
    """Display monitoring setup recommendations."""

    print("\n" + "=" * 60)
    print("MONITORING SETUP GUIDE")
    print("=" * 60)

    print("""
📊 KEY METRICS TO MONITOR

┌────────────────────────────────────────────────────────────┐
│ Metric              │ Warning     │ Critical   │ Action    │
├────────────────────────────────────────────────────────────┤
│ Query latency p95   │ > 100ms     │ > 500ms    │ Tune ef   │
│ Memory usage        │ > 80%       │ > 90%      │ Scale up  │
│ Disk usage          │ > 80%       │ > 90%      │ Add disk  │
│ Error rate          │ > 1%        │ > 5%       │ Debug     │
│ Import rate         │ < expected  │ -          │ Optimize  │
└────────────────────────────────────────────────────────────┘

🔔 ALERTING RECOMMENDATIONS

1. Health Endpoint Checks (every 30s):
   GET /v1/.well-known/ready
   GET /v1/.well-known/live

2. Query Latency (every 5m):
   Run test queries, alert if p95 > threshold

3. Resource Usage (every 1m):
   Monitor memory, disk, CPU via metrics endpoint

4. Error Monitoring:
   Log and alert on 5xx errors, timeouts

📈 PROMETHEUS METRICS (Self-Hosted)

Enable with environment variable:
  PROMETHEUS_MONITORING_ENABLED=true

Key metrics:
  - weaviate_queries_total
  - weaviate_query_latency_seconds
  - weaviate_objects_count
  - weaviate_batch_operations_total

🔍 DEBUGGING CHECKLIST

□ Check /v1/.well-known/ready returns 200
□ Check /v1/nodes for shard health
□ Check memory usage via monitoring
□ Review slow query logs
□ Check batch import error rates
□ Verify client connection pooling
    """)


def main():
    print("=" * 60)
    print("Tutorial 25: Monitoring & Health Checks")
    print("=" * 60)

    client = get_client()

    # Run health checks
    health = check_health(client)
    print_health_report(health)

    # Get node stats
    node_stats = get_node_stats(client)
    print_node_stats(node_stats)

    # Get collection stats
    collection_stats = get_collection_stats(client)
    print_collection_stats(collection_stats)

    # Show monitoring guide
    show_monitoring_guide()

    client.close()
    print("\n✅ Monitoring check complete!")


if __name__ == "__main__":
    main()
