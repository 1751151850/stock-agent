# AI 选股助手

基于 LLM function calling 的自动选股 Agent，支持自然语言选股需求。

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

```bash
# 使用 OpenAI
export OPENAI_API_KEY="your-openai-api-key"

# 或使用 Anthropic
export ANTHROPIC_API_KEY="your-anthropic-api-key"
```

如果使用 Anthropic，需要修改 `config.yaml` 中的 `provider` 为 `anthropic`。

### 3. 启动应用

```bash
streamlit run web/app.py
```

## 项目结构

- `agent/` — Agent 核心调度逻辑和 LLM 客户端
- `skills/` — 选股策略（YAML 配置 + Python 逻辑）
- `tools/` — AKShare 数据获取工具
- `web/` — Streamlit Web UI
- `tests/` — 单元测试

## 自定义策略

编辑 `skills/configs/fundamental.yaml` 可调整筛选规则和评分权重。

## 运行测试

```bash
python -m pytest tests/ -v
```
