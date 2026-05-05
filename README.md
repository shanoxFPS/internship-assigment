# Grid07 AI Engineering Assignment

A clean, local-first implementation of the three assignment phases for the Grid07 platform.

## Overview

This repository demonstrates:

- Phase 1: vector-based persona routing with cosine similarity.
- Phase 2: a three-node autonomous content engine using a LangGraph-style workflow.
- Phase 3: deep thread retrieval with prompt-injection resistance.

The code is intentionally deterministic so it can be reviewed and executed without external API keys. Optional LangGraph and LangChain Core imports are supported if you want to extend the demo later.

## Repository Structure

- `grid07_assignment/data.py` stores the personas and sample thread data.
- `grid07_assignment/phase1_router.py` implements the in-memory vector store and routing function.
- `grid07_assignment/phase2_graph.py` implements the mock search tool and the three graph nodes.
- `grid07_assignment/phase3_rag.py` builds the full-thread defense prompt and reply generator.
- `grid07_assignment/demo.py` runs all three phases end to end.
- `execution_logs.md` contains sample console output for the three required demonstrations.

## Assignment Coverage

All requested deliverables are included:

- Well-commented Python code.
- `requirements.txt`.
- `.env.example`.
- Execution logs.
- README documentation.

## How It Works

### Phase 1: Persona Routing

The router embeds the provided bot personas into an in-memory vector store and compares a new post against each persona using cosine similarity. A post is routed only when it clears the configured threshold.

### Phase 2: Autonomous Content Engine

The content engine follows three explicit nodes:

1. Decide Search
2. Web Search
3. Draft Post

The final output is always a strict JSON object with `bot_id`, `topic`, and `post_content`.

### Phase 3: Deep Thread RAG

The defense prompt includes the parent post, prior comments, and the latest human reply as untrusted data. The system instructions explicitly reject prompt injection attempts so the bot stays in character and continues the argument naturally.

## Run Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the demo:

```bash
python -m grid07_assignment.demo
```

## Included Sample Outputs

The repository also includes `execution_logs.md`, which shows the expected console-style output for:

- Phase 1 routing.
- Phase 2 JSON generation.
- Phase 3 injection defense.

## Notes

This submission is designed to be easy to review, easy to run, and easy to publish on GitHub. If you later want live LLM integration, the `.env.example` file provides the expected variable names.
