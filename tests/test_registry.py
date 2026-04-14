import pytest
from tools.registry import tool, tools_registry, get_tools_schema, execute_tool


def setup_function():
    """每个测试前清空注册表"""
    tools_registry.clear()


def test_tool_decorator_registers_function():
    @tool(
        name="test_tool",
        description="A test tool",
        parameters={
            "param1": {"type": "string", "description": "测试参数"}
        }
    )
    def test_func(param1: str) -> dict:
        return {"result": param1}

    assert len(tools_registry) == 1
    assert tools_registry[0]["name"] == "test_tool"
    assert tools_registry[0]["description"] == "A test tool"
    assert tools_registry[0]["func"] is test_func


def test_tool_decorator_preserves_function_behavior():
    @tool(
        name="echo_tool",
        description="Echo input",
        parameters={"msg": {"type": "string", "description": "消息"}}
    )
    def echo(msg: str) -> dict:
        return {"echo": msg}

    result = echo(msg="hello")
    assert result == {"echo": "hello"}


def test_get_tools_schema_returns_openai_format():
    @tool(
        name="my_tool",
        description="My tool desc",
        parameters={
            "code": {"type": "string", "description": "股票代码"}
        }
    )
    def my_func(code: str) -> dict:
        return {}

    schema = get_tools_schema()
    assert len(schema) == 1
    assert schema[0]["type"] == "function"
    assert schema[0]["function"]["name"] == "my_tool"
    assert schema[0]["function"]["description"] == "My tool desc"
    assert "code" in schema[0]["function"]["parameters"]["properties"]


def test_execute_tool_calls_registered_function():
    @tool(
        name="add_tool",
        description="Add two numbers",
        parameters={
            "a": {"type": "integer", "description": "数字a"},
            "b": {"type": "integer", "description": "数字b"}
        }
    )
    def add(a: int, b: int) -> dict:
        return {"sum": a + b}

    result = execute_tool("add_tool", {"a": 3, "b": 5})
    assert result == {"sum": 8}


def test_execute_tool_returns_error_for_unknown_tool():
    result = execute_tool("nonexistent", {})
    assert "error" in result


def test_execute_tool_returns_error_on_exception():
    @tool(
        name="bad_tool",
        description="Will fail",
        parameters={}
    )
    def bad_func() -> dict:
        raise ValueError("something went wrong")

    result = execute_tool("bad_tool", {})
    assert "error" in result
    assert "something went wrong" in result["error"]
