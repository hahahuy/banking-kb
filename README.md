# banking-kb

GraphRAG knowledge base for banking domain FAQ and policy documents.

## Overview

Builds a hybrid knowledge graph from markdown FAQ documents using **NetworkX** (graph structure) + **SQLite** (persistence) + **keyword scoring** (retrieval). Designed to be consumed by the `banking-agent` orchestration layer via the `as_retriever()` LangChain adapter, but is fully standalone.

## Architecture

```
kb/*.md files (accounts_faq, payments_faq, risk_faq)
        │
        ▼
BankingKnowledgeBase.build_from_docs()
        │
        ├─ NetworkX graph (entities as nodes, relationships as edges)
        │
        └─ SQLite db (entities + relationships tables)
                │
                ▼
        BankingKnowledgeBase.retrieve(query, top_k)
                │
                ▼
        BankingKnowledgeBase.as_retriever() → KBRetriever (LangChain adapter)
                │
                ▼
        RetrieverTool → banking-agent specialist agents
```

## Data Model

### `BankingEntity`

| Field | Type | Description |
|-------|------|-------------|
| `name` | str | Entity name (typically a question) |
| `entity_type` | str | Type tag (e.g., `qa_pair`) |
| `description` | str | Answer / entity description |
| `source_doc` | str | Which FAQ file it came from |

### Graph

Entities are nodes; any parsed relationships are edges with a `relation_type` label. The graph enables future GraphRAG traversal (not currently used in retrieval).

### Retrieval

`retrieve(query, top_k)` performs keyword scoring against both `name` and `description` fields. Score = count of query words appearing in name + description.

## Usage

```python
from kb.knowledge_base import BankingKnowledgeBase

kb = BankingKnowledgeBase(db_path="data/kb/banking.db")
kb.build_from_docs("kb")  # parse .md files

# Direct retrieval
results = kb.retrieve("daily transfer limit", top_k=5)
# → [{description: "...", source_doc: "payments_faq", ...}, ...]

# LangChain retriever adapter
retriever = kb.as_retriever(top_k=5)
docs = retriever.invoke("interest rate savings")
# → [Document(page_content="...", metadata={...}), ...]
```

## FAQ Documents

| File | Content |
|------|---------|
| `kb/accounts_faq.md` | Account opening, balance, settings |
| `kb/payments_faq.md` | Transfers, limits, fees |
| `kb/risk_faq.md` | Fraud protection, disputes, security |

## Setup

```bash
pip install -r requirements.txt

# Build the knowledge base from FAQ docs
python -c "
from kb.knowledge_base import BankingKnowledgeBase
kb = BankingKnowledgeBase()
kb.build_from_docs('kb')
print('KB populated:', kb.graph.number_of_nodes(), 'entities')
"

# Or run tests (which build a temp DB)
python -m pytest tests/ -v
```

## Requirements

- Python 3.10+
- `networkx>=3.0`
- `sqlite-utils>=3.0`
- `langchain-core` (for `Document` and `RetrieverTool` in `as_retriever()`)

## Testing

```bash
python -m pytest tests/ -v
```
