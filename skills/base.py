import yaml
from pathlib import Path


class BaseSkill:
    """Skill 基类：加载 YAML 策略配置，提供规则访问和 prompt 生成能力"""

    def __init__(self, config_path: str):
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"配置文件不存在: {config_path}")
        with open(path, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)

    def get_rules(self) -> list[dict]:
        """返回策略规则列表"""
        return self.config.get("rules", [])

    def get_scoring_weights(self) -> dict[str, float]:
        """返回评分权重字典"""
        return self.config.get("scoring", {})

    def to_prompt(self) -> str:
        """将策略规则转为自然语言，用于注入 LLM system prompt"""
        lines = []
        lines.append(f"## 策略: {self.config['name']}")
        lines.append(f"{self.config.get('description', '')}")
        lines.append("")

        for rule in self.get_rules():
            lines.append(f"### {rule['name']}")
            for cond in rule["conditions"]:
                period = f"（{cond['period']}）" if "period" in cond else ""
                lines.append(f"- {cond['metric']} {cond['operator']} {cond['value']}{period}")
            lines.append("")

        weights = self.get_scoring_weights()
        if weights:
            lines.append("### 评分权重")
            for name, weight in weights.items():
                lines.append(f"- {name}: {weight}")

        return "\n".join(lines)
