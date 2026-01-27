"""
Tutorial 23: Memory Management in Weaviate
==========================================
Optimize memory usage with quantization and configuration tuning.

Run: python implementation.py
"""

import os
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import (
    Configure,
    Property,
    DataType,
    VectorDistances,
)
from dotenv import load_dotenv

load_dotenv()


def get_client():
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
    )


def estimate_memory_usage(
    num_vectors: int,
    dimensions: int,
    quantization: str = "none"
) -> dict:
    """
    Estimate memory usage for a collection.

    Returns memory estimates in GB.
    """

    # Base: 4 bytes per float32 dimension
    bytes_per_vector = dimensions * 4

    # HNSW overhead: ~500 bytes per vector (connections, metadata)
    hnsw_overhead = 500

    base_memory = num_vectors * (bytes_per_vector + hnsw_overhead)

    # Apply quantization reduction
    reductions = {
        "none": 1.0,
        "bq": 0.03,      # Binary: 32x reduction
        "pq": 0.10,      # Product: ~90% reduction
        "sq": 0.25,      # Scalar: 4x reduction
    }

    reduction = reductions.get(quantization, 1.0)
    final_memory = base_memory * reduction

    return {
        "num_vectors": num_vectors,
        "dimensions": dimensions,
        "quantization": quantization,
        "base_memory_gb": base_memory / (1024**3),
        "final_memory_gb": final_memory / (1024**3),
        "reduction_percent": (1 - reduction) * 100
    }


def print_memory_estimates():
    """Show memory estimates for different configurations."""

    print("\n📊 MEMORY ESTIMATION EXAMPLES")
    print("=" * 60)

    scenarios = [
        (1_000_000, 1536, "none"),      # 1M OpenAI embeddings
        (1_000_000, 1536, "pq"),        # With PQ
        (1_000_000, 1536, "bq"),        # With BQ
        (10_000_000, 384, "none"),      # 10M small embeddings
        (10_000_000, 384, "sq"),        # With SQ
    ]

    for num_vectors, dims, quant in scenarios:
        est = estimate_memory_usage(num_vectors, dims, quant)
        print(f"\n{est['num_vectors']:,} vectors × {dims}d ({quant.upper() or 'No'} quantization):")
        print(f"   Base memory:  {est['base_memory_gb']:.2f} GB")
        print(f"   Final memory: {est['final_memory_gb']:.2f} GB")
        if est['reduction_percent'] > 0:
            print(f"   Reduction:    {est['reduction_percent']:.0f}%")


def create_memory_optimized_collection(client, name: str, strategy: str):
    """
    Create collections with different memory optimization strategies.
    """

    if client.collections.exists(name):
        client.collections.delete(name)

    if strategy == "default":
        # Standard configuration - highest quality, most memory
        client.collections.create(
            name=name,
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                Property(name="content", data_type=DataType.TEXT),
            ]
        )

    elif strategy == "pq":
        # Product Quantization - best balance of memory/quality
        client.collections.create(
            name=name,
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            vector_index_config=Configure.VectorIndex.hnsw(
                quantizer=Configure.VectorIndex.Quantizer.pq(
                    segments=0,           # Auto-determine segments
                    centroids=256,        # 256 centroids per segment
                    training_limit=100000 # Train on first 100k vectors
                )
            ),
            properties=[
                Property(name="content", data_type=DataType.TEXT),
            ]
        )

    elif strategy == "bq":
        # Binary Quantization - maximum compression
        client.collections.create(
            name=name,
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            vector_index_config=Configure.VectorIndex.hnsw(
                quantizer=Configure.VectorIndex.Quantizer.bq(
                    rescore_limit=200  # Re-rank top 200 with full vectors
                )
            ),
            properties=[
                Property(name="content", data_type=DataType.TEXT),
            ]
        )

    elif strategy == "low_memory_hnsw":
        # Reduced HNSW connections - less memory, slightly lower recall
        client.collections.create(
            name=name,
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            vector_index_config=Configure.VectorIndex.hnsw(
                max_connections=8,           # Default is 64
                ef_construction=64,          # Default is 128
                distance_metric=VectorDistances.COSINE,
            ),
            properties=[
                Property(name="content", data_type=DataType.TEXT),
            ]
        )

    print(f"✓ Created collection '{name}' with {strategy} strategy")


def show_memory_optimization_guide():
    """Display memory optimization recommendations."""

    print("\n" + "=" * 60)
    print("MEMORY OPTIMIZATION GUIDE")
    print("=" * 60)

    print("""
📋 QUANTIZATION OPTIONS (choose one)

┌──────────────────────────────────────────────────────────┐
│ Strategy    │ Compression │ Quality   │ Best For         │
├──────────────────────────────────────────────────────────┤
│ None        │ 1x          │ Highest   │ Small datasets   │
│ SQ (Scalar) │ 4x          │ Very High │ Quality-focused  │
│ PQ (Product)│ ~10x        │ High      │ Balanced         │
│ BQ (Binary) │ 32x         │ Good      │ Cost-focused     │
└──────────────────────────────────────────────────────────┘

🎯 RECOMMENDED STARTING POINTS

• < 100K vectors:    No quantization needed
• 100K - 1M vectors: Consider PQ if memory constrained
• 1M - 10M vectors:  PQ recommended
• > 10M vectors:     BQ for cost efficiency, PQ for quality

⚙️  HNSW TUNING FOR MEMORY

Reduce max_connections to lower memory:
• Default: 64 connections
• Memory-optimized: 16-32 connections
• Trade-off: Slightly lower recall

Compensate with higher ef (query time):
• Increase ef from default 100 to 200-400
• Maintains quality at cost of query latency

🔧 ENVIRONMENT VARIABLES

# Set memory limit for Go runtime
GOMEMLIMIT=4GiB

# Warning thresholds
MEMORY_WARNING_PERCENTAGE=80
MEMORY_READONLY_PERCENTAGE=90

# Limit resources automatically
LIMIT_RESOURCES=true
    """)


def demonstrate_configurations(client):
    """Create example collections with different strategies."""

    print("\n📦 Creating example collections...")

    strategies = ["default", "pq", "bq", "low_memory_hnsw"]
    for strategy in strategies:
        create_memory_optimized_collection(
            client,
            f"MemoryDemo_{strategy}",
            strategy
        )

    print("\n✓ Created 4 collections with different memory strategies")
    print("   Compare configurations in Weaviate console")


def cleanup(client):
    """Remove demo collections."""
    for name in ["MemoryDemo_default", "MemoryDemo_pq",
                 "MemoryDemo_bq", "MemoryDemo_low_memory_hnsw"]:
        if client.collections.exists(name):
            client.collections.delete(name)


def main():
    print("=" * 60)
    print("Tutorial 23: Memory Management in Weaviate")
    print("=" * 60)

    # Show memory estimates
    print_memory_estimates()

    # Show optimization guide
    show_memory_optimization_guide()

    # Create demo collections
    client = get_client()
    demonstrate_configurations(client)

    # Cleanup
    print("\n🧹 Cleaning up demo collections...")
    cleanup(client)

    client.close()
    print("\n✅ Tutorial complete!")


if __name__ == "__main__":
    main()
