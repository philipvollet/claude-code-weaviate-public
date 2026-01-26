"""
Claude Code with Weaviate - Shared Utilities
============================================
Reusable Weaviate Cloud client and helper functions for all examples.

WEAVIATE CLOUD CONNECTION
-------------------------
Every example in this project connects to Weaviate Cloud.
To get started:
1. Create a free cluster at https://console.weaviate.cloud/
2. Copy your cluster URL and API key
3. Set them in your .env file (see .env.example)
"""

import os
from dotenv import load_dotenv
import weaviate
from weaviate.classes.init import Auth

# Load environment variables from .env file
load_dotenv()


# =============================================================================
# WEAVIATE CLOUD CONNECTION
# =============================================================================
# Copy this section to the top of any new example file

def get_weaviate_client() -> weaviate.WeaviateClient:
    """
    Connect to Weaviate Cloud.

    Requires environment variables:
        - WEAVIATE_URL: Your Weaviate Cloud cluster URL
        - WEAVIATE_API_KEY: Your Weaviate Cloud API key

    Get these from: https://console.weaviate.cloud/

    Returns:
        Connected WeaviateClient instance

    Example:
        >>> client = get_weaviate_client()
        >>> print(client.is_ready())  # True
        >>> client.close()
    """
    url = os.getenv("WEAVIATE_URL")
    api_key = os.getenv("WEAVIATE_API_KEY")

    if not url or not api_key:
        raise ValueError(
            "Missing Weaviate Cloud credentials!\n"
            "1. Create a cluster at https://console.weaviate.cloud/\n"
            "2. Copy .env.example to .env\n"
            "3. Add your WEAVIATE_URL and WEAVIATE_API_KEY"
        )

    # Connect to Weaviate Cloud
    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=url,
        auth_credentials=Auth.api_key(api_key)
    )

    return client


# =============================================================================
# INLINE CONNECTION TEMPLATE
# =============================================================================
# Use this template directly in examples that don't import weaviate_utils

WEAVIATE_CONNECTION_TEMPLATE = '''
# -----------------------------------------------------------------------------
# WEAVIATE CLOUD CONNECTION
# -----------------------------------------------------------------------------
# 1. Sign up at https://console.weaviate.cloud/ (free tier available)
# 2. Create a cluster and copy your credentials
# 3. Set environment variables or replace the values below

import os
import weaviate
from weaviate.classes.init import Auth
from dotenv import load_dotenv

load_dotenv()

client = weaviate.connect_to_weaviate_cloud(
    cluster_url=os.getenv("WEAVIATE_URL"),
    auth_credentials=Auth.api_key(os.getenv("WEAVIATE_API_KEY"))
)

# Verify connection
print(f"Connected to Weaviate: {client.is_ready()}")
'''


# =============================================================================
# LLM MODEL SELECTION
# =============================================================================

def get_llm_model() -> str:
    """
    Get the LLM model identifier based on available API keys.

    Checks for API keys in order: Anthropic > OpenAI > Google

    Returns:
        Model string for DSPy (e.g., 'claude-sonnet-4-5')
    """
    if os.getenv("ANTHROPIC_API_KEY"):
        return "claude-sonnet-4-5"
    elif os.getenv("OPENAI_API_KEY"):
        return "gpt-4o"
    elif os.getenv("GEMINI_API_KEY"):
        return "gemini-2.0-flash"
    else:
        raise ValueError(
            "No LLM API key found!\n"
            "Set one of: ANTHROPIC_API_KEY, OPENAI_API_KEY, or GEMINI_API_KEY"
        )


# =============================================================================
# CONNECTION TEST
# =============================================================================

def test_connection():
    """
    Test Weaviate Cloud connection and print cluster info.

    Run this file directly to verify your setup:
        python examples/weaviate_utils.py
    """
    print("=" * 60)
    print("WEAVIATE CLOUD CONNECTION TEST")
    print("=" * 60)

    try:
        client = get_weaviate_client()
        print(f"✓ Connected successfully!")
        print(f"✓ Cluster ready: {client.is_ready()}")

        # Get cluster info
        meta = client.get_meta()
        print(f"✓ Weaviate version: {meta.get('version', 'unknown')}")

        # List collections
        collections = client.collections.list_all()
        if collections:
            print(f"✓ Collections: {list(collections.keys())}")
        else:
            print("✓ No collections yet (empty cluster)")

        client.close()
        print("\n✓ Connection test PASSED!")
        return True

    except Exception as e:
        print(f"\n✗ Connection test FAILED: {e}")
        return False


if __name__ == "__main__":
    test_connection()
