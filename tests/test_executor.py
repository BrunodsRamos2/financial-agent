import sqlite3
import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path
from agent.state import AgentState
from agent.nodes.executor import executor_node, MAX_RETRIES

BASE_STATE: AgentState = {
    "messages": [],
    "question": "How many customers?",
    "sql_query": "",
    "sql_error": "",
    "sql_result": None,
    "retry_count": 0,
    "out_of_scope": False,
    "answer": "",
}

@pytest.fixture(autouse=True)
def mock_writer(monkeypatch):
    mock = MagicMock(return_value=lambda x: None)
    monkeypatch.setattr("agent.nodes.executor.get_stream_writer", mock)

@pytest.fixture()
def in_memory_db(monkeypatch, tmp_path):
    """Create a temporary SQLite DB with a customer table for testing."""
    db_path = tmp_path / "test.db"
    conn = sqlite3.connect(db_path)
    conn.execute("CREATE TABLE customer (id INTEGER PRIMARY KEY, name TEXT)")
    conn.execute("INSERT INTO customer VALUES (1, 'Acme')")
    conn.commit()
    conn.close()
    monkeypatch.setattr("agent.nodes.executor.DB_PATH", db_path)
    return db_path

def test_valid_query_returns_result(in_memory_db):
    state = {**BASE_STATE, "sql_query": "SELECT COUNT(*) as total FROM customer"}
    result = executor_node(state)
    assert result["sql_result"] is not None
    assert result["sql_error"] == ""
    assert result["retry_count"] == 0

def test_invalid_query_sets_error_and_increments_retry(in_memory_db):
    state = {**BASE_STATE, "sql_query": "SELECT * FROM nonexistent_table"}
    result = executor_node(state)
    assert result["sql_error"] != ""
    assert result["sql_result"] is None
    assert result["retry_count"] == 1

def test_retry_count_increments_from_existing(in_memory_db):
    state = {**BASE_STATE, "sql_query": "BAD SQL $$", "retry_count": 1}
    result = executor_node(state)
    assert result["retry_count"] == 2

def test_third_failure_reaches_max_retries(in_memory_db):
    state = {**BASE_STATE, "sql_query": "INVALID", "retry_count": 2}
    result = executor_node(state)
    assert result["retry_count"] == MAX_RETRIES
    assert result["sql_error"] != ""

def test_max_retries_value():
    assert MAX_RETRIES == 3
