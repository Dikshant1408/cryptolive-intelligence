"""
Unit tests for RAGSystem
"""

import os
import tempfile
import pytest
from unittest.mock import Mock, patch

from rag_system import RAGSystem, Document


# -------------------------------------------------
# Fixtures
# -------------------------------------------------
@pytest.fixture
def temp_db_path():
    """Temporary database path."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    if os.path.exists(path):
        os.unlink(path)


@pytest.fixture
def rag_system(temp_db_path):
    """Fresh RAG system instance."""
    return RAGSystem(db_path=temp_db_path)


@pytest.fixture
def sample_documents():
    return [
        Document(
            id="1",
            content="Python is a programming language",
            metadata={"type": "definition"},
        ),
        Document(
            id="2",
            content="Machine learning uses algorithms to learn patterns",
            metadata={"type": "concept"},
        ),
        Document(
            id="3",
            content="Natural language processing deals with text",
            metadata={"type": "field"},
        ),
    ]


# -------------------------------------------------
# CRUD Tests
# -------------------------------------------------
def test_add_document(rag_system, sample_documents):
    doc = sample_documents[0]
    rag_system.add_document(doc)

    retrieved = rag_system.get_document(doc.id)
    assert retrieved is not None
    assert retrieved.content == doc.content
    assert retrieved.metadata == doc.metadata


def test_add_multiple_documents(rag_system, sample_documents):
    rag_system.add_documents(sample_documents)

    for doc in sample_documents:
        retrieved = rag_system.get_document(doc.id)
        assert retrieved is not None


def test_update_document(rag_system, sample_documents):
    doc = sample_documents[0]
    rag_system.add_document(doc)

    updated = Document(
        id=doc.id,
        content="Python is a high-level programming language",
        metadata={"type": "updated_definition"},
    )

    rag_system.update_document(updated)

    retrieved = rag_system.get_document(doc.id)
    assert retrieved.content == updated.content
    assert retrieved.metadata == updated.metadata


def test_delete_document(rag_system, sample_documents):
    doc = sample_documents[0]
    rag_system.add_document(doc)

    assert rag_system.get_document(doc.id) is not None
    rag_system.delete_document(doc.id)
    assert rag_system.get_document(doc.id) is None


def test_get_nonexistent_document(rag_system):
    assert rag_system.get_document("missing") is None


# -------------------------------------------------
# Search Tests
# -------------------------------------------------
def test_search_documents(rag_system, sample_documents):
    rag_system.add_documents(sample_documents)

    results = rag_system.search("programming", top_k=2)

    assert isinstance(results, list)
    assert len(results) <= 2

    for r in results:
        assert hasattr(r, "document")
        assert hasattr(r, "score")
        assert isinstance(r.score, float)


def test_search_empty_database(rag_system):
    results = rag_system.search("query")
    assert results == []


def test_search_with_metadata_filter(rag_system, sample_documents):
    rag_system.add_documents(sample_documents)

    results = rag_system.search(
        "programming",
        metadata_filter={"type": "definition"},
    )

    for r in results:
        assert r.document.metadata.get("type") == "definition"


def test_search_similarity_scores(rag_system, sample_documents):
    rag_system.add_documents(sample_documents)
    results = rag_system.search("Python programming")

    if results:
        scores = [r.score for r in results]
        assert all(0.0 <= s <= 1.0 for s in scores)
        assert scores == sorted(scores, reverse=True)


def test_empty_query_search(rag_system, sample_documents):
    rag_system.add_documents(sample_documents)
    results = rag_system.search("")
    assert isinstance(results, list)


# -------------------------------------------------
# LLM Integration Test
# -------------------------------------------------
@patch("rag_system.openai.OpenAI")
def test_generate_response(mock_openai, rag_system, sample_documents):
    mock_client = Mock()
    mock_openai.return_value = mock_client

    mock_response = Mock()
    mock_response.choices = [
        Mock(message=Mock(content="Python is a versatile programming language."))
    ]
    mock_client.chat.completions.create.return_value = mock_response

    rag_system.add_documents(sample_documents)
    response = rag_system.generate_response("What is Python?")

    assert response == "Python is a versatile programming language."
    mock_client.chat.completions.create.assert_called_once()


# -------------------------------------------------
# Persistence Test
# -------------------------------------------------
def test_database_persistence(temp_db_path, sample_documents):
    rag1 = RAGSystem(db_path=temp_db_path)
    rag1.add_documents(sample_documents)

    rag2 = RAGSystem(db_path=temp_db_path)

    for doc in sample_documents:
        retrieved = rag2.get_document(doc.id)
        assert retrieved is not None
        assert retrieved.content == doc.content


# -------------------------------------------------
# Edge Case Tests
# -------------------------------------------------
def test_large_document_handling(rag_system):
    large_content = "Large text " * 1000
    doc = Document(id="large", content=large_content, metadata={})

    rag_system.add_document(doc)
    retrieved = rag_system.get_document("large")

    assert retrieved.content == large_content


def test_special_characters_in_content(rag_system):
    content = "Special chars !@#$%^&*()_+-=[]{}|;':\",./<>?"
    doc = Document(id="special", content=content, metadata={})

    rag_system.add_document(doc)
    retrieved = rag_system.get_document("special")

    assert retrieved.content == content
