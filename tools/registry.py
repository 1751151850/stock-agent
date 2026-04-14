import json
from typing import Any, Callable

tools_registry: list[dict] = []


def tool(name: str, description: str, parameters: dict):
    """装饰器：注册 tool 的元信息，供 LLM function calling 使用"""
    def decorator(func: Callable) -> Callable:
        tools_registry.append({
            "name": name,
            "description": description,
            "parameters": parameters,
            "func": func,
        })
        return func
    return decorator


def get_tools_schema() -> list[dict]:
    """将已注册的 tools 转为 OpenAI function calling 格式的 schema"""
    schema_list = []
    for t in tools_registry:
        properties = {}
        required = []
        for param_name, param_info in t["parameters"].items():
            properties[param_name] = {
                "type": param_info.get("type", "string"),
                "description": param_info.get("description", ""),
            }
            required.append(param_name)

        schema_list.append({
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t["description"],
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                },
            },
        })
    return schema_list


def execute_tool(name: str, arguments: dict) -> dict:
    """根据名称查找并执行已注册的 tool"""
    for t in tools_registry:
        if t["name"] == name:
            try:
                return t["func"](**arguments)
            except Exception as e:
                return {"error": f"{type(e).__name__}: {str(e)}"}
    return {"error": f"Tool '{name}' not found"}
