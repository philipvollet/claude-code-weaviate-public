# Blog Draft Template for Agency Writers

> Use this template structure for all 20 tutorial blog posts.

---

## Standard Blog Draft Structure

Each `BLOG_DRAFT.md` follows this outline:

### 1. Title & Hook (50-100 words)
- Catchy title with the pattern name
- Opening hook that addresses a real problem
- Quick preview of what readers will build

### 2. Learning Objectives (3-5 bullets)
- Specific, measurable outcomes
- What the reader will be able to do after reading

### 3. Prerequisites
- Required accounts (Weaviate Cloud, API keys)
- Technical requirements (Python version, packages)
- Estimated time to complete

### 4. The Problem (100-150 words)
- Describe a realistic scenario
- Why this matters in production
- What challenges exist without this solution

### 5. Architecture Overview
- Mermaid diagram showing the flow
- Brief explanation of components
- How data flows through the system

### 6. Step-by-Step Implementation (5-7 steps)
Each step includes:
- **What we're doing** (1-2 sentences)
- **Code block** with comments
- **Explanation** of key lines
- **Expected output** or behavior

### 7. Testing & Validation
- Example queries to try
- Expected outputs
- How to verify it's working

### 8. Common Issues & Troubleshooting
- 2-3 common problems and solutions
- Error messages and what they mean

### 9. Extending the Example
- 2-3 ideas for enhancements
- Links to related patterns

### 10. Conclusion & Next Steps
- Summary of what was built
- Link to next tutorial in sequence
- Call to action

---

## Key Aspects to Cover Per Pattern

### Router Agent (Tutorials 01, 10, 19)
- Tool definition with clear docstrings
- DSPy signature for tool selection
- Handling unknown queries gracefully
- Conversation history management

### Sequential Agent (Tutorials 02, 09, 11, 13)
- Initial vs followup signatures
- Iteration limits and termination
- Action history tracking
- Multi-step reasoning

### Naive RAG (Tutorials 03, 06, 08, 12)
- Hybrid search configuration
- Context window management
- Prompt engineering for answers
- Handling no results

### Hierarchical RAG (Tutorials 04, 14)
- Pydantic models for filters
- Two-stage retrieval
- Natural language to structured query
- Complex filter combinations

### Query Agent (Tutorials 05, 18)
- Weaviate's built-in agent setup
- Collection configuration
- Automatic filter generation
- Response formatting

### Memory Agent (Tutorials 07, 15, 17)
- Memory collection schema
- Storing and retrieving memories
- Session isolation
- Memory relevance scoring

### Elysia Framework (Tutorials 16, 20)
- Tree-based orchestration
- Async tool definitions
- Decision flow configuration
- Multi-tool coordination

---

## Writing Guidelines for Agency

1. **Voice**: Technical but approachable, like explaining to a smart colleague
2. **Code**: Always include complete, runnable examples
3. **Diagrams**: Every post needs at least one visual
4. **Length**: 1500-2500 words per post
5. **SEO**: Include keywords naturally (Weaviate, vector database, AI agents, RAG)
