# tests/test_llm_client.py
import pytest
from unittest.mock import patch, MagicMock
from agent.llm_client import LLMClient, LLMResponse


def test_llm_response_no_tool_calls():
    resp = LLMResponse(content="你好", tool_calls=[])
    assert resp.content == "你好"
    assert resp.has_tool_calls() is False


def test_llm_response_with_tool_calls():
    calls = [{"name": "get_stock_info", "arguments": {"stock_code": "600519"}}]
    resp = LLMResponse(content=None, tool_calls=calls)
    assert resp.has_tool_calls() is True
    assert resp.tool_calls[0]["name"] == "get_stock_info"


def test_create_openai_client():
    client = LLMClient(provider="openai", api_key="test-key", model="gpt-4o")
    assert client.provider == "openai"
    assert client.model == "gpt-4o"


def test_create_anthropic_client():
    client = LLMClient(provider="anthropic", api_key="test-key", model="claude-sonnet-4-20250514")
    assert client.provider == "anthropic"
    assert client.model == "claude-sonnet-4-20250514"


def test_invalid_provider_raises():
    with pytest.raises(ValueError, match="不支持的 LLM provider"):
        LLMClient(provider="invalid", api_key="key", model="model")
