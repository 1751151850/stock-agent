# web/app.py
import os
import sys
import yaml
import streamlit as st

# 将项目根目录加入 path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent.core import StockAgent
from agent.llm_client import LLMClient
from skills.fundamental import FundamentalSkill
from tools.registry import tools_registry

# 导入 tools 以触发注册
import tools.stock_data  # noqa: F401
import tools.industry_data  # noqa: F401


def load_config() -> dict:
    config_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def init_agent() -> StockAgent:
    """初始化 Agent（缓存到 session_state 避免重复创建）"""
    if "agent" not in st.session_state:
        config = load_config()
        provider = config["llm"]["provider"]
        llm_config = config["llm"][provider]

        # 支持环境变量替换
        api_key = llm_config["api_key"]
        if api_key.startswith("${") and api_key.endswith("}"):
            env_var = api_key[2:-1]
            api_key = os.environ.get(env_var, "")
            if not api_key:
                st.error(f"请设置环境变量 {env_var}")
                st.stop()

        llm_client = LLMClient(
            provider=provider,
            api_key=api_key,
            model=llm_config["model"],
        )

        # 加载 Skills
        skill_path = os.path.join(os.path.dirname(__file__), "..", "skills", "configs", "fundamental.yaml")
        fundamental_skill = FundamentalSkill(skill_path)

        # 创建 Agent
        st.session_state.agent = StockAgent(
            llm_client=llm_client,
            tools=tools_registry,
            skills=[fundamental_skill],
        )

    return st.session_state.agent


def show_sidebar():
    """侧边栏：显示当前策略配置"""
    with st.sidebar:
        st.header("策略配置")

        skill_path = os.path.join(os.path.dirname(__file__), "..", "skills", "configs", "fundamental.yaml")
        with open(skill_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)

        st.subheader(config["name"])
        st.caption(config.get("description", ""))

        for rule in config.get("rules", []):
            with st.expander(rule["name"]):
                for cond in rule["conditions"]:
                    period = f" ({cond['period']})" if "period" in cond else ""
                    st.write(f"- {cond['metric']} {cond['operator']} {cond['value']}{period}")

        st.subheader("评分权重")
        for name, weight in config.get("scoring", {}).items():
            st.write(f"- {name}: {weight}")


def main():
    st.set_page_config(page_title="AI 选股助手", page_icon="📊", layout="wide")
    st.title("📊 AI 选股助手")

    show_sidebar()

    agent = init_agent()

    # 初始化对话历史（用于 UI 展示）
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "你好，我是你的 AI 选股助手。请告诉我你的选股需求，比如：\n- 帮我从消费板块选几只基本面好的股票\n- 分析一下贵州茅台的基本面\n- 哪些股票 ROE 连续3年大于 20%"}
        ]

    # 展示对话历史
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # 用户输入
    if user_input := st.chat_input("请输入你的选股需求..."):
        # 显示用户消息
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Agent 处理
        with st.chat_message("assistant"):
            with st.spinner("正在分析中..."):
                response = agent.run(user_input)
            st.markdown(response)

        st.session_state.messages.append({"role": "assistant", "content": response})


if __name__ == "__main__":
    main()
