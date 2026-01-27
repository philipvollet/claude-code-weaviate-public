"""
Tutorial 24: Performance Tuning in Weaviate
==========================================
Optimize query latency, throughput, and import speed.

Run: python implementation.py
"""

import os
import time
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from dotenv import load_dotenv

load_dotenv()


def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )


def create_tuned_collection(client, name: str, profile: str):
    """Create collections with different performance profiles."""

    if client.collections.exists(name):
        client.collections.delete(name)

    profiles = {
        "balanced": {
            "ef": 100,
            "ef_construction": 128,
            "max_connections": 64,
        },
        "high_recall": {
            "ef": 256,
            "ef_construction": 256,
            "max_connections": 128,
        },
        "low_latency": {
            "ef": 50,
            "ef_construction": 64,
            "max_connections": 32,
        },
        "fast_import": {
            "ef": 100,
            "ef_construction": 64,
            "max_connections": 32,
        }
    }

    config = profiles.get(profile, profiles["balanced"])

    client.collections.create(
        name=name,
        vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
        vector_index_config=Configure.VectorIndex.hnsw(
            ef=config["ef"],
            ef_construction=config["ef_construction"],
            max_connections=config["max_connections"],
            cleanup_interval_seconds=300,
            dynamic_ef_min=50,
            dynamic_ef_max=500,
            dynamic_ef_factor=8,
        ),
        properties=[
            Property(name="content", data_type=DataType.TEXT),
            Property(name="category", data_type=DataType.TEXT),
        ]
    )

    print(f"✓ Created '{name}' with {profile} profile: {config}")


def benchmark_batch_import(client, collection_name: str, num_objects: int):
    """Benchmark batch import performance."""

    collection = client.collections.get(collection_name)

    # Generate test data
    test_data = [
        {"content": f"Test document number {i} with some content for vectorization",
         "category": f"category_{i % 10}"}
        for i in range(num_objects)
    ]

    # Benchmark batch import
    start = time.time()

    with collection.batch.dynamic() as batch:
        for item in test_data:
            batch.add_object(properties=item)

    elapsed = time.time() - start
    rate = num_objects / elapsed

    print(f"\n📊 Import Benchmark ({collection_name}):")
    print(f"   Objects: {num_objects:,}")
    print(f"   Time: {elapsed:.2f}s")
    print(f"   Rate: {rate:.0f} objects/sec")

    return rate


def benchmark_queries(client, collection_name: str, num_queries: int = 100):
    """Benchmark query performance."""

    collection = client.collections.get(collection_name)

    queries = [
        "document about technology",
        "content with information",
        "test search query",
        "sample text document",
        "category search example",
    ]

    # Warm-up
    for q in queries[:2]:
        collection.query.near_text(query=q, limit=10)

    # Benchmark
    start = time.time()

    for i in range(num_queries):
        q = queries[i % len(queries)]
        collection.query.near_text(query=q, limit=10)

    elapsed = time.time() - start
    avg_latency = (elapsed / num_queries) * 1000  # ms

    print(f"\n📊 Query Benchmark ({collection_name}):")
    print(f"   Queries: {num_queries}")
    print(f"   Total time: {elapsed:.2f}s")
    print(f"   Avg latency: {avg_latency:.1f}ms")
    print(f"   QPS: {num_queries / elapsed:.1f}")

    return avg_latency


def show_tuning_guide():
    """Display performance tuning recommendations."""

    print("\n" + "=" * 60)
    print("PERFORMANCE TUNING GUIDE")
    print("=" * 60)

    print("""
🎯 QUERY OPTIMIZATION

┌─────────────────────────────────────────────────────────────┐
│ Goal              │ Parameter      │ Recommendation         │
├─────────────────────────────────────────────────────────────┤
│ Lower latency     │ ef             │ Decrease (50-100)      │
│ Higher recall     │ ef             │ Increase (200-500)     │
│ Better throughput │ Connection pool│ Reuse client objects   │
└─────────────────────────────────────────────────────────────┘

💡 Query Tips:
• Use filters to reduce search space
• Limit results to what you need
• Use hybrid search for better relevance
• Enable query caching for repeated queries

📦 IMPORT OPTIMIZATION

┌─────────────────────────────────────────────────────────────┐
│ Goal              │ Technique                               │
├─────────────────────────────────────────────────────────────┤
│ Faster imports    │ Use batch.dynamic() with auto-sizing    │
│ Lower memory      │ Reduce efConstruction                   │
│ Better quality    │ Increase efConstruction                 │
│ Parallel imports  │ Use multiple batch workers              │
└─────────────────────────────────────────────────────────────┘

💡 Import Tips:
• batch.dynamic() auto-adjusts batch size
• Skip vectorization if you have vectors
• Disable real-time indexing for bulk loads
• Monitor import progress with callbacks

⚙️  HNSW PARAMETER EFFECTS

ef (Query Time):
  Lower (50)  → Faster queries, lower recall
  Higher (500)→ Slower queries, higher recall

efConstruction (Index Build):
  Lower (64)  → Faster imports, lower quality index
  Higher (256)→ Slower imports, higher quality index

maxConnections (Memory & Quality):
  Lower (16)  → Less memory, lower recall
  Higher (128)→ More memory, higher recall

🔧 PROFILE RECOMMENDATIONS

For Real-Time Applications:
  ef=100, efConstruction=128, maxConnections=64

For Batch Analytics:
  ef=200, efConstruction=256, maxConnections=64

For Cost-Sensitive Deployments:
  ef=50, efConstruction=64, maxConnections=32
    """)


def demonstrate_client_reuse():
    """Show importance of client reuse."""

    print("\n📊 Client Reuse Benchmark")
    print("-" * 40)

    # Bad: Creating new client each time
    start = time.time()
    for _ in range(5):
        client = get_client()
        client.close()
    new_client_time = time.time() - start

    # Good: Reusing client
    client = get_client()
    start = time.time()
    for _ in range(5):
        _ = client.is_ready()  # Simple operation
    reuse_time = time.time() - start
    client.close()

    print(f"   New client each time: {new_client_time:.2f}s")
    print(f"   Reusing client:       {reuse_time:.4f}s")
    print(f"   ⚡ Reuse is {new_client_time/reuse_time:.0f}x faster")


def main():
    print("=" * 60)
    print("Tutorial 24: Performance Tuning")
    print("=" * 60)

    # Show tuning guide
    show_tuning_guide()

    # Demonstrate client reuse
    demonstrate_client_reuse()

    # Create and benchmark different profiles
    client = get_client()

    print("\n📦 Creating test collections...")
    profiles = ["balanced", "high_recall", "low_latency"]
    for profile in profiles:
        create_tuned_collection(client, f"PerfTest_{profile}", profile)

    # Note: Full benchmarking would require more data
    print("\n💡 For real benchmarks, load 10K+ objects and run queries")

    # Cleanup
    print("\n🧹 Cleaning up...")
    for profile in profiles:
        if client.collections.exists(f"PerfTest_{profile}"):
            client.collections.delete(f"PerfTest_{profile}")

    client.close()
    print("\n✅ Tutorial complete!")


if __name__ == "__main__":
    main()
