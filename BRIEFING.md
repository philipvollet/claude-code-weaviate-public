# Claude Code with Weaviate - Project Briefing

> Complete guide to 25 production-ready tutorials for building AI agents with Weaviate vector database.

---

## Quick Navigation

- [Project Overview](#project-overview)
- [7 Agentic Patterns](#7-agentic-patterns)
- [20 Tutorials by Domain](#20-tutorials-by-domain)
- [Operations Guides](#operations-guides-5-tutorials)
- [Useful Resources](#useful-resources)
- [Getting Started](#getting-started)

---

## Project Overview

This repository contains **25 complete tutorials** demonstrating how to build AI agents using Weaviate as the vector database backend, plus 5 Weaviate operations guides. Each tutorial includes:

| File | Purpose |
|------|---------|
| `README.md` | Technical documentation with architecture diagrams |
| `implementation.py` | Complete, runnable Python code |
| `BLOG_DRAFT.md` | Agency-ready blog post with step-by-step instructions |

**Target audience:** Developers building production AI applications with RAG, agents, and vector search.

---

## 7 Agentic Patterns

| Pattern | What It Does | Best For | Example |
|---------|--------------|----------|---------|
| **Router Agent** | LLM selects one tool based on user intent | Single-action queries | "Search for headphones" → search tool |
| **Sequential Agent** | Chains multiple tools until task complete | Multi-step workflows | Compare products → search → analyze → summarize |
| **Naive RAG** | Simple retrieve-then-generate | Q&A over documents | "What's your return policy?" |
| **Hierarchical RAG** | LLM builds filters, then searches | Complex constraints | "Laptops under $1000 with 16GB RAM" |
| **Query Agent** | Weaviate's built-in natural language query | Quick prototyping | Zero-config search across collections |
| **Memory Agent** | Vector DB stores conversation/user memory | Personalization | Remember user preferences across sessions |
| **Elysia Framework** | Decision tree orchestration | Complex routing logic | Multi-step recommendation flows |

---

## 20 Agentic Tutorials by Domain

### E-Commerce (4 tutorials)
Build intelligent shopping assistants with product search, comparison, and filtering.

| # | Tutorial | Pattern | Difficulty | Links |
|---|----------|---------|------------|-------|
| 01 | Product Search Router | Router Agent | Beginner | [README](content/ecommerce/01-product-search-router/README.md) · [Code](content/ecommerce/01-product-search-router/implementation.py) · [Blog](content/ecommerce/01-product-search-router/BLOG_DRAFT.md) |
| 02 | Product Comparison | Sequential Agent | Intermediate | [README](content/ecommerce/02-product-comparison/README.md) · [Code](content/ecommerce/02-product-comparison/implementation.py) · [Blog](content/ecommerce/02-product-comparison/BLOG_DRAFT.md) |
| 03 | Product Q&A | Naive RAG | Beginner | [README](content/ecommerce/03-product-qa/README.md) · [Code](content/ecommerce/03-product-qa/implementation.py) · [Blog](content/ecommerce/03-product-qa/BLOG_DRAFT.md) |
| 04 | Smart Filters | Hierarchical RAG | Advanced | [README](content/ecommerce/04-smart-filters/README.md) · [Code](content/ecommerce/04-smart-filters/implementation.py) · [Blog](content/ecommerce/04-smart-filters/BLOG_DRAFT.md) |

**Data:** [25 products](content/ecommerce/data.json) with names, descriptions, prices, categories, ratings

---

### Customer Support (3 tutorials)
Automate ticket routing, knowledge base search, and context-aware support.

| # | Tutorial | Pattern | Difficulty | Links |
|---|----------|---------|------------|-------|
| 05 | Ticket Routing | Query Agent | Beginner | [README](content/support/05-ticket-routing/README.md) · [Code](content/support/05-ticket-routing/implementation.py) · [Blog](content/support/05-ticket-routing/BLOG_DRAFT.md) |
| 06 | KB Search | Naive RAG | Beginner | [README](content/support/06-kb-search/README.md) · [Code](content/support/06-kb-search/implementation.py) · [Blog](content/support/06-kb-search/BLOG_DRAFT.md) |
| 07 | Context Agent | Memory Agent | Intermediate | [README](content/support/07-context-agent/README.md) · [Code](content/support/07-context-agent/implementation.py) · [Blog](content/support/07-context-agent/BLOG_DRAFT.md) |

**Data:** [20 tickets + 15 KB articles](content/support/data.json) with status, priority, categories

---

### Healthcare (2 tutorials)
Safe medical Q&A with disclaimers and multi-step symptom assessment.

| # | Tutorial | Pattern | Difficulty | Links |
|---|----------|---------|------------|-------|
| 08 | Medical FAQ | Naive RAG | Beginner | [README](content/healthcare/08-medical-faq/README.md) · [Code](content/healthcare/08-medical-faq/implementation.py) · [Blog](content/healthcare/08-medical-faq/BLOG_DRAFT.md) |
| 09 | Symptom Triage | Sequential Agent | Intermediate | [README](content/healthcare/09-symptom-triage/README.md) · [Code](content/healthcare/09-symptom-triage/implementation.py) · [Blog](content/healthcare/09-symptom-triage/BLOG_DRAFT.md) |

**Data:** [20 medical FAQs](content/healthcare/data.json) with severity levels and disclaimers

---

### Recruiting (2 tutorials)
Bi-directional job-candidate matching and recruiter research workflows.

| # | Tutorial | Pattern | Difficulty | Links |
|---|----------|---------|------------|-------|
| 10 | Job Matcher | Router Agent | Beginner | [README](content/recruiting/10-job-matcher/README.md) · [Code](content/recruiting/10-job-matcher/implementation.py) · [Blog](content/recruiting/10-job-matcher/BLOG_DRAFT.md) |
| 11 | Recruiter Assistant | Sequential Agent | Intermediate | [README](content/recruiting/11-recruiter-assistant/README.md) · [Code](content/recruiting/11-recruiter-assistant/implementation.py) · [Blog](content/recruiting/11-recruiter-assistant/BLOG_DRAFT.md) |

**Data:** [15 jobs + 15 candidates](content/recruiting/data.json) with skills, experience, locations

---

### Legal (2 tutorials)
Case law search and contract analysis with citation handling.

| # | Tutorial | Pattern | Difficulty | Links |
|---|----------|---------|------------|-------|
| 12 | Case Search | Naive RAG | Beginner | [README](content/legal/12-case-search/README.md) · [Code](content/legal/12-case-search/implementation.py) · [Blog](content/legal/12-case-search/BLOG_DRAFT.md) |
| 13 | Contract Analysis | Sequential Agent | Intermediate | [README](content/legal/13-contract-analysis/README.md) · [Code](content/legal/13-contract-analysis/implementation.py) · [Blog](content/legal/13-contract-analysis/BLOG_DRAFT.md) |

**Data:** [20 legal documents](content/legal/data.json) with case types, jurisdictions, outcomes

---

### Real Estate (2 tutorials)
Natural language property search and buyer preference learning.

| # | Tutorial | Pattern | Difficulty | Links |
|---|----------|---------|------------|-------|
| 14 | Property Search | Hierarchical RAG | Advanced | [README](content/realestate/14-property-search/README.md) · [Code](content/realestate/14-property-search/implementation.py) · [Blog](content/realestate/14-property-search/BLOG_DRAFT.md) |
| 15 | Buyer Preferences | Memory Agent | Intermediate | [README](content/realestate/15-buyer-preferences/README.md) · [Code](content/realestate/15-buyer-preferences/implementation.py) · [Blog](content/realestate/15-buyer-preferences/BLOG_DRAFT.md) |

**Data:** [20 properties](content/realestate/data.json) with addresses, prices, features, status

---

### Entertainment (3 tutorials)
Movie recommendations with Elysia, watch history tracking, and quick lookup.

| # | Tutorial | Pattern | Difficulty | Links |
|---|----------|---------|------------|-------|
| 16 | Movie Recommender | Elysia Framework | Intermediate | [README](content/entertainment/16-movie-recommender/README.md) · [Code](content/entertainment/16-movie-recommender/implementation.py) · [Blog](content/entertainment/16-movie-recommender/BLOG_DRAFT.md) |
| 17 | Watch History | Memory Agent | Intermediate | [README](content/entertainment/17-watch-history/README.md) · [Code](content/entertainment/17-watch-history/implementation.py) · [Blog](content/entertainment/17-watch-history/BLOG_DRAFT.md) |
| 18 | Movie Lookup | Query Agent | Beginner | [README](content/entertainment/18-movie-lookup/README.md) · [Code](content/entertainment/18-movie-lookup/implementation.py) · [Blog](content/entertainment/18-movie-lookup/BLOG_DRAFT.md) |

**Data:** [25 movies](content/entertainment/data.json) with titles, genres, ratings, directors

---

### Developer Tools (2 tutorials)
Documentation search and multi-repository knowledge aggregation.

| # | Tutorial | Pattern | Difficulty | Links |
|---|----------|---------|------------|-------|
| 19 | Docs Search | Router Agent | Beginner | [README](content/devtools/19-docs-search/README.md) · [Code](content/devtools/19-docs-search/implementation.py) · [Blog](content/devtools/19-docs-search/BLOG_DRAFT.md) |
| 20 | Multi-Repo Agent | Elysia Framework | Intermediate | [README](content/devtools/20-multi-repo-agent/README.md) · [Code](content/devtools/20-multi-repo-agent/implementation.py) · [Blog](content/devtools/20-multi-repo-agent/BLOG_DRAFT.md) |

**Data:** [20 documentation entries](content/devtools/data.json) with languages, doc types, repos

---

## Operations Guides (5 tutorials)
Best practices for running Weaviate in production: multi-tenancy, memory optimization, performance tuning, and monitoring.

| # | Tutorial | Topic | Difficulty | Links |
|---|----------|-------|------------|-------|
| 21 | Multi-Tenancy Setup | Configure tenant isolation for SaaS apps | Beginner | [README](content/operations/21-multi-tenancy-setup/README.md) · [Code](content/operations/21-multi-tenancy-setup/implementation.py) · [Blog](content/operations/21-multi-tenancy-setup/BLOG_DRAFT.md) |
| 22 | Multi-Tenancy Assessment | Decision framework: when to use MT | Beginner | [README](content/operations/22-multi-tenancy-assessment/README.md) · [Code](content/operations/22-multi-tenancy-assessment/implementation.py) · [Blog](content/operations/22-multi-tenancy-assessment/BLOG_DRAFT.md) |
| 23 | Memory Management | Quantization (PQ/BQ/SQ) & optimization | Intermediate | [README](content/operations/23-memory-management/README.md) · [Code](content/operations/23-memory-management/implementation.py) · [Blog](content/operations/23-memory-management/BLOG_DRAFT.md) |
| 24 | Performance Tuning | HNSW parameters & query optimization | Intermediate | [README](content/operations/24-performance-tuning/README.md) · [Code](content/operations/24-performance-tuning/implementation.py) · [Blog](content/operations/24-performance-tuning/BLOG_DRAFT.md) |
| 25 | Monitoring & Health | Health checks, metrics, alerting | Beginner | [README](content/operations/25-monitoring-health/README.md) · [Code](content/operations/25-monitoring-health/implementation.py) · [Blog](content/operations/25-monitoring-health/BLOG_DRAFT.md) |

**Key topics covered:**
- Tenant states (ACTIVE, INACTIVE, OFFLOADED)
- Vector quantization for memory reduction (up to 90% savings)
- HNSW tuning: ef, efConstruction, maxConnections
- Prometheus metrics and alerting

---

## Useful Resources

### Weaviate Documentation

| Resource | Description | Link |
|----------|-------------|------|
| **Weaviate Quickstart** | Get up and running in 10 minutes | [weaviate.io/developers/weaviate/quickstart](https://weaviate.io/developers/weaviate/quickstart) |
| **Hybrid Search** | Combine semantic + keyword search for better results | [weaviate.io/developers/weaviate/search/hybrid](https://weaviate.io/developers/weaviate/search/hybrid) |
| **Filters** | Filter results by properties (price, date, category) | [weaviate.io/developers/weaviate/search/filters](https://weaviate.io/developers/weaviate/search/filters) |
| **Generative Search** | RAG with Weaviate's built-in generative module | [weaviate.io/developers/weaviate/search/generative](https://weaviate.io/developers/weaviate/search/generative) |
| **Python Client** | Official Python client documentation | [weaviate.io/developers/weaviate/client-libraries/python](https://weaviate.io/developers/weaviate/client-libraries/python) |
| **Collections** | Managing schemas and data | [weaviate.io/developers/weaviate/manage-data/collections](https://weaviate.io/developers/weaviate/manage-data/collections) |

### Weaviate Agents

| Resource | Description | Link |
|----------|-------------|------|
| **Query Agent** | Built-in natural language query service | [weaviate.io/developers/agents/query-agent](https://weaviate.io/developers/agents/query-agent) |
| **Agents Overview** | All Weaviate agentic services | [weaviate.io/developers/agents](https://weaviate.io/developers/agents) |

### Weaviate Operations (for tutorials 21-25)

| Resource | Description | Link |
|----------|-------------|------|
| **Multi-Tenancy** | Tenant isolation and configuration | [weaviate.io/developers/weaviate/manage-data/multi-tenancy](https://weaviate.io/developers/weaviate/manage-data/multi-tenancy) |
| **Vector Index Config** | HNSW tuning and performance | [weaviate.io/developers/weaviate/config-refs/schema/vector-index](https://weaviate.io/developers/weaviate/config-refs/schema/vector-index) |
| **Compression (PQ/BQ/SQ)** | Memory optimization with quantization | [weaviate.io/developers/weaviate/configuration/compression](https://weaviate.io/developers/weaviate/configuration/compression) |
| **Monitoring** | Prometheus metrics and observability | [weaviate.io/developers/weaviate/configuration/monitoring](https://weaviate.io/developers/weaviate/configuration/monitoring) |
| **Best Practices** | Production deployment recommendations | [weaviate.io/developers/weaviate/best-practices](https://weaviate.io/developers/weaviate/best-practices) |

### Weaviate Blog Posts

| Article | Description | Link |
|---------|-------------|------|
| **What is Agentic RAG?** | Deep dive into agentic retrieval patterns | [weaviate.io/blog/what-is-agentic-rag](https://weaviate.io/blog/what-is-agentic-rag) |
| **Building AI Agents** | Comprehensive guide to agent architectures | [weaviate.io/blog/ai-agents](https://weaviate.io/blog/ai-agents) |
| **Hybrid Search Explained** | Understanding BM25 + vector fusion | [weaviate.io/blog/hybrid-search-explained](https://weaviate.io/blog/hybrid-search-explained) |
| **Vector Search Use Cases** | Real-world applications across industries | [weaviate.io/blog/vector-search-use-cases](https://weaviate.io/blog/vector-search-use-cases) |

### Frameworks & Tools

| Tool | Description | Link |
|------|-------------|------|
| **DSPy** | Structured LLM programming with signatures and modules | [dspy.ai](https://dspy.ai/) |
| **Elysia** | Weaviate's decision tree agent orchestration framework | [github.com/weaviate/elysia](https://github.com/weaviate/elysia) |
| **Weaviate Cloud** | Managed Weaviate clusters (free tier available) | [console.weaviate.cloud](https://console.weaviate.cloud/) |

### LLM Providers

| Provider | Description | Link |
|----------|-------------|------|
| **Anthropic (Claude)** | Claude models - recommended for these tutorials | [anthropic.com](https://www.anthropic.com/) |
| **OpenAI** | GPT models - compatible alternative | [openai.com](https://openai.com/) |
| **Google AI** | Gemini models - compatible alternative | [ai.google.dev](https://ai.google.dev/) |

---

## Getting Started

### 1. Clone & Setup

```bash
git clone https://github.com/philipvollet/claude-code-weaviate.git
cd claude-code-weaviate
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your credentials:
```
WEAVIATE_URL=https://your-cluster.weaviate.network
WEAVIATE_API_KEY=your-weaviate-key
ANTHROPIC_API_KEY=your-anthropic-key
```

### 3. Run a Tutorial

```bash
# Run any tutorial
python content/ecommerce/01-product-search-router/implementation.py

# Or run the pattern examples
python examples/03_naive_rag.py
```

### 4. Explore the Content

- **Start with:** [Tutorial 03 - Product Q&A](content/ecommerce/03-product-qa/) (simplest RAG pattern)
- **Then try:** [Tutorial 01 - Router Agent](content/ecommerce/01-product-search-router/) (tool selection)
- **Advanced:** [Tutorial 04 - Smart Filters](content/ecommerce/04-smart-filters/) (hierarchical RAG)

---

## File Structure

```
claude-code-weaviate/
├── BRIEFING.md                 # This file
├── README.md                   # Project overview
├── CLAUDE.md                   # Claude Code instructions
├── requirements.txt            # Python dependencies
├── .env.example                # Environment template
│
├── docs/
│   ├── agentic_workflows_guide.md   # Comprehensive pattern guide
│   └── weaviate-reference.md        # API reference
│
├── examples/                   # 7 pattern examples
│   ├── 01_router_agent.py
│   ├── 02_sequential_agent.py
│   ├── 03_naive_rag.py
│   ├── 04_hierarchical_rag.py
│   ├── 05_query_agent.py
│   ├── 06_elysia_example.py
│   └── 07_memory_agent.py
│
└── content/                    # 25 tutorials
    ├── CONTENT_PLAN.md         # Master content plan
    ├── BLOG_TEMPLATE.md        # Blog format guide
    ├── ecommerce/              # 4 tutorials + data.json
    ├── support/                # 3 tutorials + data.json
    ├── healthcare/             # 2 tutorials + data.json
    ├── recruiting/             # 2 tutorials + data.json
    ├── legal/                  # 2 tutorials + data.json
    ├── realestate/             # 2 tutorials + data.json
    ├── entertainment/          # 3 tutorials + data.json
    ├── devtools/               # 2 tutorials + data.json
    └── operations/             # 5 operations guides
```

---

## Content Plan & Blog Template

For content creators and agencies:

- **[CONTENT_PLAN.md](content/CONTENT_PLAN.md)** - Master plan with completion status and all links
- **[BLOG_TEMPLATE.md](content/BLOG_TEMPLATE.md)** - Standard format for blog posts

---

## License

MIT - See [LICENSE](LICENSE)
