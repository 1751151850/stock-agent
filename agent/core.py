# agent/core.py
import json
from agent.llm_client import LLMClient, LLMResponse


class StockAgent:
    """选股 Agent 核心：编排 LLM、Skills、Tools 完成选股任务"""

    def __init__(self, llm_client: LLMClient, tools: list[dict], skills: list):
        self.llm = llm_client
        self.tools = {t["name"]: t for t in tools}
        self.skills = skills
        self.conversation_history: list[dict] = []

    def run(self, user_input: str) -> str:
        """
        处理用户输入，返回选股结果

        Args:
            user_input: 用户的自然语言选股需求

        Returns:
            Agent 的文本回复
        """
        system_prompt = self._build_system_prompt()
        tools_schema = self._get_tools_schema()

        # 添加用户消息到历史
        self.conversation_history.append({"role": "user", "content": user_input})

        # 调用 LLM
        response = self.llm.chat(
            system=system_prompt,
            messages=self.conversation_history,
            tools=tools_schema if tools_schema else None,
        )

        # 循环处理 tool calls
        max_iterations = 10  # 防止无限循环
        iteration = 0
        while response.has_tool_calls() and iteration < max_iterations:
            iteration += 1

            # 记录 assistant 的 tool call 消息
            tool_call_msg = {
                "role": "assistant",
                "content": response.content,
                "tool_calls": response.tool_calls,
            }

            # 执行每个 tool call 并收集结果
            tool_results = []
            for call in response.tool_calls:
                result = self._execute_tool(call["name"], call["arguments"])
                tool_results.append({
                    "role": "tool",
                    "tool_call_id": call.get("id", ""),
                    "content": json.dumps(result, ensure_ascii=False),
                })

            # 将 tool call 和结果加入消息，继续对话
            messages = self.conversation_history + [tool_call_msg] + tool_results
            response = self.llm.chat(
                system=system_prompt,
                messages=messages,
                tools=tools_schema if tools_schema else None,
            )

        # 记录最终回复到对话历史
        final_content = response.content or "抱歉，我无法完成这次分析。"
        self.conversation_history.append({"role": "assistant", "content": final_content})

        return final_content

    def _build_system_prompt(self) -> str:
        """将 Skills 的规则注入系统 prompt"""
        skills_text = ""
        for skill in self.skills:
            skills_text += skill.to_prompt() + "\n\n"

        return f"""你是一个专业的 A 股选股助手。你根据用户的选股需求，调用工具获取股票数据，然后按照以下选股策略规则进行分析和筛选。

请严格按照以下策略规则进行分析：

{skills_text}

工作流程：
1. 理解用户的选股需求（行业、偏好等）
2. 调用工具获取相关数据（板块成分股、财报、估值等）
3. 根据策略规则对股票进行筛选和评分
4. 输出推荐股票列表，包含关键指标和推荐理由

输出格式要求：
- 推荐的每只股票需要列出：股票代码、名称、关键指标（ROE、PE、PB、资产负债率等）、综合评分、推荐理由
- 按评分从高到低排序
- 如果没有满足条件的股票，如实告知用户"""

    def _get_tools_schema(self) -> list[dict]:
        """生成 tools 的 schema（OpenAI function calling 格式）"""
        schema_list = []
        for t in self.tools.values():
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

    def _execute_tool(self, name: str, arguments: dict) -> dict:
        """执行指定的 tool"""
        tool_entry = self.tools.get(name)
        if not tool_entry:
            return {"error": f"Tool '{name}' not found"}
        try:
            return tool_entry["func"](**arguments)
        except Exception as e:
            return {"error": f"{type(e).__name__}: {str(e)}"}
