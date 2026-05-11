"""GraphRAG knowledge base for banking domain."""

import networkx as nx
import sqlite_utils
from pathlib import Path
from .entities import BankingEntity


class BankingKnowledgeBase:
    """GraphRAG knowledge base using NetworkX + SQLite."""

    def __init__(self, db_path: str = "data/kb/banking.db"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.graph = nx.Graph()
        self.db = sqlite_utils.Database(db_path)

    def add_entity(self, entity: BankingEntity) -> None:
        """Add entity to graph and database."""
        self.graph.add_node(
            entity.name,
            entity_type=entity.entity_type,
            description=entity.description,
            source_doc=entity.source_doc,
        )
        self.db["entities"].insert({
            "name": entity.name,
            "entity_type": entity.entity_type,
            "description": entity.description,
            "source_doc": entity.source_doc,
        }, ignore=True)

    def add_relationship(
        self, from_entity: str, to_entity: str, relation_type: str
    ) -> None:
        """Add edge between entities."""
        self.graph.add_edge(
            from_entity, to_entity, relation=relation_type
        )
        self.db["relationships"].insert({
            "from_entity": from_entity,
            "to_entity": to_entity,
            "relation_type": relation_type,
        }, ignore=True)

    def retrieve(self, query: str, top_k: int = 5) -> list[dict]:
        """Retrieve most relevant entities for a query."""
        query_lower = query.lower()
        scored = []
        for node, data in self.graph.nodes(data=True):
            score = sum(
                1 for kw in query_lower.split()
                if kw in data.get("description", "").lower()
                or kw in node.lower()
            )
            if score > 0:
                scored.append((score, data))
        scored.sort(reverse=True)
        return [item for _, item in scored[:top_k]]

    def build_from_docs(self, docs_dir: str = "data/kb") -> None:
        """Parse markdown docs and populate graph."""
        docs_path = Path(docs_dir)
        for md_file in docs_path.glob("*.md"):
            doc_name = md_file.stem
            content = md_file.read_text()
            for section in content.split("## "):
                if section.strip():
                    lines = section.split("\n")
                    q = lines[0].strip()
                    if q and len(lines) > 1:
                        answer = " ".join(lines[1:]).strip()
                        entity = BankingEntity(
                            name=q,
                            entity_type="qa_pair",
                            description=answer,
                            source_doc=doc_name,
                        )
                        self.add_entity(entity)
