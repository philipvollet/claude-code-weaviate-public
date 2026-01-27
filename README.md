# Claude Code with Weaviate

> Production-ready patterns for building AI agents with Claude Code and Weaviate

[![Weaviate](https://img.shields.io/badge/Weaviate-v4-green)](https://weaviate.io)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-Ready-blue)](https://claude.ai/code)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## What's Inside

| # | Pattern | Description |
|---|---------|-------------|
| 1 | [Router Agent](examples/01_router_agent.py) | LLM-powered tool selection |
| 2 | [Sequential Multi-Agent](examples/02_sequential_agent.py) | Chained tool execution |
| 3 | [Naive RAG](examples/03_naive_rag.py) | Simple vector retrieval |
| 4 | [Hierarchical RAG](examples/04_hierarchical_rag.py) | Nested query construction |
| 5 | [Query Agent](examples/05_query_agent.py) | Weaviate's built-in service |
| 6 | [Elysia Framework](examples/06_elysia_example.py) | Decision tree orchestration |
| 7 | [Memory Pattern](examples/07_memory_agent.py) | Vector DB as memory |

## Quick Start

```bash
# Clone
git clone https://github.com/philipvollet/claude-code-weaviate.git
cd claude-code-weaviate

# Setup
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your API keys

# Run
python examples/03_naive_rag.py
```

## Prerequisites

- Python 3.10+
- [Weaviate Cloud](https://console.weaviate.cloud/) account (free tier available)
- LLM API key (Anthropic, OpenAI, or Google)

## Project Structure

```
├── docs/agentic_workflows_guide.md   # Comprehensive guide with diagrams
├── examples/                          # Runnable Python examples (7 patterns)
├── content/                           # Tutorial content (25 tutorials, 9 domains)
├── data/                              # Sample data
└── agentic_architectures.ipynb        # Interactive notebook
```

## Tutorial Content

The `content/` folder contains 25 ready-to-use tutorials across 9 domains:

| Domain | Tutorials | Description |
|--------|-----------|-------------|
| [ecommerce](content/ecommerce/) | 4 | Product search, comparison, Q&A, smart filters |
| [support](content/support/) | 3 | Ticket routing, KB search, context agent |
| [healthcare](content/healthcare/) | 2 | Medical FAQ, symptom triage |
| [recruiting](content/recruiting/) | 2 | Job matching, recruiter assistant |
| [legal](content/legal/) | 2 | Case search, contract analysis |
| [realestate](content/realestate/) | 2 | Property search, buyer preferences |
| [entertainment](content/entertainment/) | 3 | Movie recommender, watch history, lookup |
| [devtools](content/devtools/) | 2 | Docs search, multi-repo agent |
| [operations](content/operations/) | 5 | Multi-tenancy, memory management, performance, monitoring |

Each tutorial includes:
- `README.md` - Tutorial article with explanations
- `implementation.py` - Working Python code
- `BLOG_DRAFT.md` - Agency-ready blog post
- `data.json` - Synthetic data (at domain level, not for operations)

## Using with Claude Code

This repo includes `CLAUDE.md` for optimal Claude Code integration.

**Example prompts:**
- "Run the naive RAG example and explain the output"
- "Add error handling to the router agent"
- "Create a custom memory pattern for user preferences"

## Documentation

- **[BRIEFING.md](BRIEFING.md)** - Complete project briefing with all tutorial links and resources
- **[CONTENT_PLAN.md](content/CONTENT_PLAN.md)** - Master content plan with completion status

## Resources

| Resource | Link |
|----------|------|
| Weaviate Docs | [weaviate.io/developers](https://weaviate.io/developers/weaviate) |
| Query Agent | [weaviate.io/developers/agents](https://weaviate.io/developers/agents/query-agent) |
| DSPy | [dspy.ai](https://dspy.ai/) |
| Elysia | [github.com/weaviate/elysia](https://github.com/weaviate/elysia) |

## License

MIT - see [LICENSE](LICENSE)
