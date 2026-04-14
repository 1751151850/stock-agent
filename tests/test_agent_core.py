# tests/test_agent_core.py
import pytest
from unittest.mock import MagicMock, patch
from agent.core import StockAgent
from agent.llm_client import LLMResponse


@pytest.fixture
def mock_llm():
    return MagicMock()


@pytest.fixture
def mock_skill():
    skill = MagicMock()
    skill.to_prompt.return_value = "## 策略: 基本面筛选\n- ROE >= 15"
    return skill


@pytest.fixture
def sample_tools():
    return [
        {
            "name": "test_tool",
            "description": "A test tool",
            "parameters": {"param": {"type": "string", "description": "test"}},
            "func": lambda param: {"result": param},
        }
    ]


def test_agent_init(mock_llm, sample_tools, mock_skill):
    agent = StockAgent(llm_client=mock_llm, tools=sample_tools, skills=[mock_skill])
    assert "test_tool" in agent.tools
    assert len(agent.skills) == 1


def test_build_system_prompt_includes_skills(mock_llm, sample_tools, mock_skill):
    agent = StockAgent(llm_client=mock_llm, tools=sample_tools, skills=[mock_skill])
    prompt = agent._build_system_prompt()
    assert "基本面筛选" in prompt
    assert "ROE" in prompt


def test_run_without_tool_calls(mock_llm, sample_tools, mock_skill):
    """LLM 直接返回文本，不调用任何 tool"""
    mock_llm.chat.return_value = LLMResponse(content="根据分析，推荐股票A", tool_calls=[])

    agent = StockAgent(llm_client=mock_llm, tools=sample_tools, skills=[mock_skill])
    result = agent.run("推荐一只股票")

    assert "推荐股票A" in result
    assert mock_llm.chat.call_count == 1


def test_run_with_tool_calls(mock_llm, sample_tools, mock_skill):
    """LLM 先调用 tool，再返回最终结果"""
    # 第1轮：LLM 返回 tool call
    first_response = LLMResponse(
        content=None,
        tool_calls=[{"id": "call_1", "name": "test_tool", "arguments": {"param": "hello"}}],
    )
    # 第2轮：LLM 返回最终答案
    second_response = LLMResponse(content="分析完成，推荐股票B", tool_calls=[])

    mock_llm.chat.side_effect = [first_response, second_response]

    agent = StockAgent(llm_client=mock_llm, tools=sample_tools, skills=[mock_skill])
    result = agent.run("帮我分析")

    assert "推荐股票B" in result
    assert mock_llm.chat.call_count == 2


def test_execute_tool_handles_missing_tool(mock_llm, sample_tools, mock_skill):
    agent = StockAgent(llm_client=mock_llm, tools=sample_tools, skills=[mock_skill])
    result = agent._execute_tool("nonexistent", {})
    assert "error" in result


def test_conversation_history_grows(mock_llm, sample_tools, mock_skill):
    mock_llm.chat.return_value = LLMResponse(content="回复1", tool_calls=[])
    agent = StockAgent(llm_client=mock_llm, tools=sample_tools, skills=[mock_skill])

    agent.run("问题1")
    assert len(agent.conversation_history) == 2  # user + assistant

    mock_llm.chat.return_value = LLMResponse(content="回复2", tool_calls=[])
    agent.run("问题2")
    assert len(agent.conversation_history) == 4  # 累计
