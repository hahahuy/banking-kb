import pytest
import tempfile
import shutil
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from src.kb.knowledge_base import BankingKnowledgeBase
from src.kb.entities import BankingEntity


@pytest.fixture
def temp_kb():
    tmp = tempfile.mkdtemp()
    kb = BankingKnowledgeBase(db_path=f"{tmp}/test.db")
    yield kb
    shutil.rmtree(tmp)


def test_add_entity_and_retrieve(temp_kb):
    entity = BankingEntity(
        name="How do I open a savings account?",
        entity_type="qa_pair",
        description="You must be at least 18 years old and provide valid ID.",
        source_doc="accounts_faq",
    )
    temp_kb.add_entity(entity)
    results = temp_kb.retrieve("open savings account")
    assert len(results) == 1
    assert "18 years" in results[0]["description"]


def test_retrieve_empty_query(temp_kb):
    results = temp_kb.retrieve("nonexistent query xyz")
    assert len(results) == 0
