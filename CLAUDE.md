# Claude Code Project Guide

## Project Overview
**Claude Code with Weaviate** - Production-ready patterns for building AI agents with Claude Code and Weaviate vector database.

## Structure
```
├── CLAUDE.md              # You are here
├── README.md              # Project overview
├── requirements.txt       # Python dependencies
├── .env.example           # Environment template
│
├── docs/
│   ├── agentic_workflows_guide.md   # Main comprehensive guide
│   └── weaviate-reference.md        # Weaviate API reference
│
├── examples/              # Runnable Python examples
│   ├── 01_router_agent.py
│   ├── 02_sequential_agent.py
│   ├── 03_naive_rag.py
│   ├── 04_hierarchical_rag.py
│   ├── 05_query_agent.py
│   ├── 06_elysia_example.py
│   ├── 07_memory_agent.py
│   └── weaviate_utils.py  # Shared client utilities
│
├── data/                  # Sample data for examples
│
├── content/               # Tutorial content (25 tutorials across 9 domains)
│   ├── CONTENT_PLAN.md    # Master content plan
│   ├── ecommerce/         # E-commerce product catalog (4 tutorials)
│   ├── support/           # Customer support tickets (3 tutorials)
│   ├── healthcare/        # Medical knowledge base (2 tutorials)
│   ├── recruiting/        # Job & candidate matching (2 tutorials)
│   ├── legal/             # Legal document analysis (2 tutorials)
│   ├── realestate/        # Property listings (2 tutorials)
│   ├── entertainment/     # Media recommendations (3 tutorials)
│   ├── devtools/          # Developer documentation (2 tutorials)
│   └── operations/        # Weaviate operations guides (5 tutorials)
│
└── agentic_architectures.ipynb  # Interactive notebook
```

## 7 Agentic Patterns
1. **Router Agent** - LLM selects tools based on user input
2. **Sequential Multi-Agent** - Chained tool execution until task complete
3. **Naive RAG** - Vector retrieval as a simple tool
4. **Hierarchical RAG** - Nested agent constructs filters/queries
5. **Query Agent** - Weaviate's built-in agentic service
6. **Elysia Framework** - Decision tree-based orchestration
7. **Memory Pattern** - Vector DB for long-term memory

## Key Technologies
- **Weaviate v4** - Vector database (Python client)
- **DSPy** - Structured LLM outputs
- **Elysia** - Agent orchestration
- **LLMs**: Claude, GPT, Gemini

## Environment Variables
```bash
ANTHROPIC_API_KEY=...   # or OPENAI_API_KEY / GEMINI_API_KEY
WEAVIATE_URL=...        # Weaviate Cloud cluster URL
WEAVIATE_API_KEY=...    # Weaviate API key
```

## Content Tutorials (25 Total)
The `content/` folder contains 25 tutorials organized by domain, each with:
- `README.md` - Tutorial article with explanations
- `implementation.py` - Working Python code
- `BLOG_DRAFT.md` - Agency-ready blog post
- `data.json` - Synthetic data (at domain level, not for operations)

| Domain | Tutorials | Data Records |
|--------|-----------|--------------|
| ecommerce | 01-04 | 25 products |
| support | 05-07 | 20 tickets + 15 KB articles |
| healthcare | 08-09 | 20 articles |
| recruiting | 10-11 | 15 jobs + 15 candidates |
| legal | 12-13 | 20 documents |
| realestate | 14-15 | 20 properties |
| entertainment | 16-18 | 25 media items |
| devtools | 19-20 | 20 docs |
| operations | 21-25 | N/A (infrastructure guides) |

## Common Tasks
- **Run example**: `python examples/01_router_agent.py`
- **Run tutorial**: `python content/ecommerce/01-product-search/implementation.py`
- **Add pattern**: Create `examples/XX_pattern_name.py`, update guide
- **Test connection**: `python examples/weaviate_utils.py`

## Links
- [Weaviate Docs](https://weaviate.io/developers/weaviate)
- [Query Agent](https://weaviate.io/developers/agents/query-agent)
- [DSPy](https://dspy.ai/)
- [Elysia](https://github.com/weaviate/elysia)
