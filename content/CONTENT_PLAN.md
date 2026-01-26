# Claude Code with Weaviate - Content Plan

## Overview
**20 tutorials and blog posts** covering how to build AI agents with Claude Code and Weaviate vector database.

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
└── devtools/
    ├── data.json                      # 20 documentation entries
    ├── 19-docs-search/                # Router Agent
    └── 20-multi-repo-agent/           # Elysia Framework
```

---

## 20 Tutorials Overview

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
└── implementation.py   # Complete working code:
                        #   - Weaviate connection
                        #   - Schema creation
                        #   - Data loading
                        #   - Agent implementation
                        #   - Test examples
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

All 20 tutorials have been created with:
- [x] 8 project folders with synthetic data JSON files
- [x] 20 tutorial subfolders each containing README.md and implementation.py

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
