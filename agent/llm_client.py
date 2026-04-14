# agent/llm_client.py
import json
from dataclasses import dataclass, field


@dataclass
class LLMResponse:
    """LLM 响应的统一封装"""
    content: str | None
    tool_calls: list[dict] = field(default_factory=list)

    def has_tool_calls(self) -> bool:
        return len(self.tool_calls) > 0


class LLMClient:
    """LLM 客户端抽象层，支持 OpenAI 和 Anthropic"""

    def __init__(self, provider: str, api_key: str, model: str):
        if provider not in ("openai", "anthropic"):
            raise ValueError(f"不支持的 LLM provider: {provider}")
        self.provider = provider
        self.model = model
        self.api_key = api_key

        if provider == "openai":
            from openai import OpenAI
            self.client = OpenAI(api_key=api_key)
        else:
            from anthropic import Anthropic
            self.client = Anthropic(api_key=api_key)

    def chat(self, system: str, messages: list[dict], tools: list[dict] = None) -> LLMResponse:
        """
        发送消息给 LLM 并获取响应

        Args:
            system: 系统提示词
            messages: 对话消息列表 [{"role": "user", "content": "..."}]
            tools: 工具定义列表（OpenAI function calling 格式）

        Returns:
            LLMResponse
        """
        if self.provider == "openai":
            return self._chat_openai(system, messages, tools)
        else:
            return self._chat_anthropic(system, messages, tools)

    def _chat_openai(self, system: str, messages: list[dict], tools: list[dict] = None) -> LLMResponse:
        """OpenAI API 调用"""
        full_messages = [{"role": "system", "content": system}] + messages

        kwargs = {
            "model": self.model,
            "messages": full_messages,
        }
        if tools:
            kwargs["tools"] = tools

        response = self.client.chat.completions.create(**kwargs)
        choice = response.choices[0]

        tool_calls = []
        if choice.message.tool_calls:
            for tc in choice.message.tool_calls:
                tool_calls.append({
                    "id": tc.id,
                    "name": tc.function.name,
                    "arguments": json.loads(tc.function.arguments),
                })

        return LLMResponse(
            content=choice.message.content,
            tool_calls=tool_calls,
        )

    def _chat_anthropic(self, system: str, messages: list[dict], tools: list[dict] = None) -> LLMResponse:
        """Anthropic API 调用"""
        anthropic_tools = []
        if tools:
            for t in tools:
                func = t["function"]
                anthropic_tools.append({
                    "name": func["name"],
                    "description": func["description"],
                    "input_schema": func["parameters"],
                })

        kwargs = {
            "model": self.model,
            "max_tokens": 4096,
            "system": system,
            "messages": messages,
        }
        if anthropic_tools:
            kwargs["tools"] = anthropic_tools

        response = self.client.messages.create(**kwargs)

        content = None
        tool_calls = []

        for block in response.content:
            if block.type == "text":
                content = block.text
            elif block.type == "tool_use":
                tool_calls.append({
                    "id": block.id,
                    "name": block.name,
                    "arguments": block.input,
                })

        return LLMResponse(content=content, tool_calls=tool_calls)
