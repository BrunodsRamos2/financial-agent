import pytest
from agent.prompts import load_prompt

def test_load_supervisor_prompt():
    prompt = load_prompt("supervisor")
    assert isinstance(prompt, str)
    assert len(prompt) > 0

def test_load_sql_agent_prompt_with_schema():
    schema = "CREATE TABLE customer (id INTEGER);"
    prompt = load_prompt("sql_agent", schema=schema)
    assert "CREATE TABLE customer" in prompt

def test_load_missing_prompt_raises():
    with pytest.raises(FileNotFoundError):
        load_prompt("nonexistent")
