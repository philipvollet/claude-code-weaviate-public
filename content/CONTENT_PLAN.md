# Claude Code with Weaviate - Content Plan

## Overview
**25 tutorials and blog posts** covering how to build AI agents with Claude Code and Weaviate vector database, plus Weaviate operations guides.

---

## Project Structure

```
content/
├── CONTENT_PLAN.md
│
├── ecommerce/
│   ├── data.json                      # 25 products
│   ├── 01-product-search-router/      # Router Agent
│   ├── 02-product-comparison/         # Sequential Agent
│   ├── 03-product-qa/                 # Naive RAG
│   └── 04-smart-filters/              # Hierarchical RAG
│
├── support/
│   ├── data.json                      # 20 tickets + KB articles
│   ├── 05-ticket-routing/             # Query Agent
│   ├── 06-kb-search/                  # Naive RAG
│   └── 07-context-agent/              # Memory Agent
│
├── healthcare/
│   ├── data.json                      # 20 medical FAQs
│   ├── 08-medical-faq/                # Naive RAG
│   └── 09-symptom-triage/             # Sequential Agent
│
├── recruiting/
│   ├── data.json                      # 15 jobs + 15 candidates
│   ├── 10-job-matcher/                # Router Agent
│   └── 11-recruiter-assistant/        # Sequential Agent
│
├── legal/
│   ├── data.json                      # 20 legal documents
│   ├── 12-case-search/                # Naive RAG
│   └── 13-contract-analysis/          # Sequential Agent
│
├── realestate/
│   ├── data.json                      # 20 property listings
│   ├── 14-property-search/            # Hierarchical RAG
│   └── 15-buyer-preferences/          # Memory Agent
│
├── entertainment/
│   ├── data.json                      # 25 movies/shows
│   ├── 16-movie-recommender/          # Elysia Framework
│   ├── 17-watch-history/              # Memory Agent
│   └── 18-movie-lookup/               # Query Agent
│
├── devtools/
│   ├── data.json                      # 20 documentation entries
│   ├── 19-docs-search/                # Router Agent
│   └── 20-multi-repo-agent/           # Elysia Framework
│
└── operations/                        # Weaviate operations guides
    ├── 21-multi-tenancy-setup/        # Multi-tenancy configuration
    ├── 22-multi-tenancy-assessment/   # When to use multi-tenancy
    ├── 23-memory-management/          # Memory optimization
    ├── 24-performance-tuning/         # HNSW tuning & query optimization
    └── 25-monitoring-health/          # Health checks & observability
```

---

## 25 Tutorials Overview

| # | Project | Tutorial | Pattern | Difficulty |
|---|---------|----------|---------|------------|
| 01 | ecommerce | Product Search with Tool Selection | Router Agent | Beginner |
| 02 | ecommerce | Multi-Step Product Comparison | Sequential Agent | Intermediate |
| 03 | ecommerce | Product Q&A Assistant | Naive RAG | Beginner |
| 04 | ecommerce | Natural Language Product Filters | Hierarchical RAG | Advanced |
| 05 | support | Automated Ticket Routing | Query Agent | Beginner |
| 06 | support | Knowledge Base Search | Naive RAG | Beginner |
| 07 | support | Context-Aware Support Agent | Memory Agent | Intermediate |
| 08 | healthcare | Medical FAQ Bot | Naive RAG | Beginner |
| 09 | healthcare | Symptom Triage Pipeline | Sequential Agent | Intermediate |
| 10 | recruiting | Job-Candidate Matcher | Router Agent | Beginner |
| 11 | recruiting | Recruiter Research Assistant | Sequential Agent | Intermediate |
| 12 | legal | Legal Case Search | Naive RAG | Beginner |
| 13 | legal | Contract Analysis Pipeline | Sequential Agent | Intermediate |
| 14 | realestate | Smart Property Search | Hierarchical RAG | Advanced |
| 15 | realestate | Buyer Preference Memory | Memory Agent | Intermediate |
| 16 | entertainment | Movie Recommendation Bot | Elysia Framework | Intermediate |
| 17 | entertainment | Personalized Watch History | Memory Agent | Intermediate |
| 18 | entertainment | Quick Movie Lookup | Query Agent | Beginner |
| 19 | devtools | Documentation Search Agent | Router Agent | Beginner |
| 20 | devtools | Multi-Repo Knowledge Agent | Elysia Framework | Intermediate |
| 21 | operations | Multi-Tenancy Setup | Operations Guide | Beginner |
| 22 | operations | Multi-Tenancy Assessment | Operations Guide | Beginner |
| 23 | operations | Memory Management | Operations Guide | Intermediate |
| 24 | operations | Performance Tuning | Operations Guide | Intermediate |
| 25 | operations | Monitoring & Health | Operations Guide | Beginner |

---

## Each Tutorial Contains

```
tutorial-folder/
├── README.md           # Full article draft with:
│                       #   - Introduction & learning goals
│                       #   - Pattern explanation
│                       #   - Architecture diagram (Mermaid)
│                       #   - Step-by-step implementation
│                       #   - Example queries & outputs
│                       #   - Extension ideas
│                       #   - Resources
│
├── implementation.py   # Complete working code:
│                       #   - Weaviate connection
│                       #   - Schema creation
│                       #   - Data loading
│                       #   - Agent implementation
│                       #   - Test examples
│
└── BLOG_DRAFT.md       # Agency-ready blog draft with:
                        #   - Resource links table
                        #   - Step-by-step tutorial format
                        #   - Code snippets with explanations
                        #   - Example outputs
                        #   - Troubleshooting section
                        #   - Extension ideas
```

---

## Datasets Per Project

| Project | Records | Key Fields |
|---------|---------|------------|
| ecommerce | 25 products | name, description, price, category, brand, rating, in_stock |
| support | 20 tickets + 15 KB articles | title, content, status, priority, category |
| healthcare | 20 FAQs | question, answer, category, severity, disclaimer |
| recruiting | 15 jobs + 15 candidates | title, description, skills, experience, location |
| legal | 20 documents | title, content, case_type, jurisdiction, year |
| realestate | 20 listings | address, description, price, beds, baths, sqft, type |
| entertainment | 25 titles | title, description, genre, year, rating, director |
| devtools | 20 docs | title, content, language, doc_type, repo |

---

## Completion Status

All 25 tutorials have been created with:
- [x] 8 project folders with synthetic data JSON files
- [x] 20 agentic tutorial subfolders each containing README.md and implementation.py
- [x] 5 operations guide subfolders for infrastructure topics

### Phase 1: Setup - COMPLETE
- [x] Create folder structure (8 project folders + 20 tutorial subfolders)
- [x] Generate synthetic data files (8 JSON files)

### Phase 2: Beginner Tutorials (9 tutorials) - COMPLETE
- [x] 01-product-search-router
- [x] 03-product-qa
- [x] 05-ticket-routing
- [x] 06-kb-search
- [x] 08-medical-faq
- [x] 10-job-matcher
- [x] 12-case-search
- [x] 18-movie-lookup
- [x] 19-docs-search

### Phase 3: Intermediate Tutorials (9 tutorials) - COMPLETE
- [x] 02-product-comparison
- [x] 07-context-agent
- [x] 09-symptom-triage
- [x] 11-recruiter-assistant
- [x] 13-contract-analysis
- [x] 15-buyer-preferences
- [x] 16-movie-recommender
- [x] 17-watch-history
- [x] 20-multi-repo-agent

### Phase 4: Advanced Tutorials (2 tutorials) - COMPLETE
- [x] 04-smart-filters
- [x] 14-property-search

### Phase 5: Blog Drafts (20 tutorials) - COMPLETE
All tutorials now have BLOG_DRAFT.md files ready for agency use.

### Phase 6: Operations Guides (5 tutorials) - COMPLETE
- [x] 21-multi-tenancy-setup
- [x] 22-multi-tenancy-assessment
- [x] 23-memory-management
- [x] 24-performance-tuning
- [x] 25-monitoring-health

---

## Blog Draft Links

| # | Tutorial | Blog Draft | Pattern |
|---|----------|------------|---------|
| 01 | product-search-router | [BLOG_DRAFT.md](./ecommerce/01-product-search-router/BLOG_DRAFT.md) | Router Agent |
| 02 | product-comparison | [BLOG_DRAFT.md](./ecommerce/02-product-comparison/BLOG_DRAFT.md) | Sequential Agent |
| 03 | product-qa | [BLOG_DRAFT.md](./ecommerce/03-product-qa/BLOG_DRAFT.md) | Naive RAG |
| 04 | smart-filters | [BLOG_DRAFT.md](./ecommerce/04-smart-filters/BLOG_DRAFT.md) | Hierarchical RAG |
| 05 | ticket-routing | [BLOG_DRAFT.md](./support/05-ticket-routing/BLOG_DRAFT.md) | Query Agent |
| 06 | kb-search | [BLOG_DRAFT.md](./support/06-kb-search/BLOG_DRAFT.md) | Naive RAG |
| 07 | context-agent | [BLOG_DRAFT.md](./support/07-context-agent/BLOG_DRAFT.md) | Memory Agent |
| 08 | medical-faq | [BLOG_DRAFT.md](./healthcare/08-medical-faq/BLOG_DRAFT.md) | Naive RAG |
| 09 | symptom-triage | [BLOG_DRAFT.md](./healthcare/09-symptom-triage/BLOG_DRAFT.md) | Sequential Agent |
| 10 | job-matcher | [BLOG_DRAFT.md](./recruiting/10-job-matcher/BLOG_DRAFT.md) | Router Agent |
| 11 | recruiter-assistant | [BLOG_DRAFT.md](./recruiting/11-recruiter-assistant/BLOG_DRAFT.md) | Sequential Agent |
| 12 | case-search | [BLOG_DRAFT.md](./legal/12-case-search/BLOG_DRAFT.md) | Naive RAG |
| 13 | contract-analysis | [BLOG_DRAFT.md](./legal/13-contract-analysis/BLOG_DRAFT.md) | Sequential Agent |
| 14 | property-search | [BLOG_DRAFT.md](./realestate/14-property-search/BLOG_DRAFT.md) | Hierarchical RAG |
| 15 | buyer-preferences | [BLOG_DRAFT.md](./realestate/15-buyer-preferences/BLOG_DRAFT.md) | Memory Agent |
| 16 | movie-recommender | [BLOG_DRAFT.md](./entertainment/16-movie-recommender/BLOG_DRAFT.md) | Elysia Framework |
| 17 | watch-history | [BLOG_DRAFT.md](./entertainment/17-watch-history/BLOG_DRAFT.md) | Memory Agent |
| 18 | movie-lookup | [BLOG_DRAFT.md](./entertainment/18-movie-lookup/BLOG_DRAFT.md) | Query Agent |
| 19 | docs-search | [BLOG_DRAFT.md](./devtools/19-docs-search/BLOG_DRAFT.md) | Router Agent |
| 20 | multi-repo-agent | [BLOG_DRAFT.md](./devtools/20-multi-repo-agent/BLOG_DRAFT.md) | Elysia Framework |
| 21 | multi-tenancy-setup | [BLOG_DRAFT.md](./operations/21-multi-tenancy-setup/BLOG_DRAFT.md) | Operations Guide |
| 22 | multi-tenancy-assessment | [BLOG_DRAFT.md](./operations/22-multi-tenancy-assessment/BLOG_DRAFT.md) | Operations Guide |
| 23 | memory-management | [BLOG_DRAFT.md](./operations/23-memory-management/BLOG_DRAFT.md) | Operations Guide |
| 24 | performance-tuning | [BLOG_DRAFT.md](./operations/24-performance-tuning/BLOG_DRAFT.md) | Operations Guide |
| 25 | monitoring-health | [BLOG_DRAFT.md](./operations/25-monitoring-health/BLOG_DRAFT.md) | Operations Guide |

---

## Blog Draft Format

Each BLOG_DRAFT.md follows a consistent structure for agency use:

1. **Title & Hook** - Compelling headline and 1-2 sentence value proposition
2. **Metadata** - Pattern type, difficulty level, estimated time
3. **Useful Resources** - Table of relevant Weaviate docs and blog posts
4. **Learning Objectives** - 4-5 bullet points of outcomes
5. **Prerequisites** - Required tools and knowledge
6. **The Problem** - Real-world scenario motivation
7. **Architecture** - Mermaid diagram with explanation
8. **Step-by-Step Implementation** - 5-7 code blocks with explanations
9. **Example Output** - Sample queries and responses
10. **Common Issues** - 2-3 troubleshooting scenarios
11. **Extending This Example** - Enhancement ideas
12. **Conclusion** - Summary and next tutorial link
13. **Resources** - Links to implementation and docs
