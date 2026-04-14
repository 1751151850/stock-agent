import os
import pytest
import yaml
from skills.base import BaseSkill


FIXTURE_YAML = os.path.join(os.path.dirname(__file__), "fixtures", "test_skill.yaml")


@pytest.fixture(autouse=True)
def create_fixture(tmp_path):
    """为测试创建临时 YAML 配置"""
    config = {
        "name": "测试策略",
        "description": "用于单元测试的策略",
        "version": "1.0",
        "rules": [
            {
                "name": "规则A",
                "conditions": [
                    {"metric": "ROE", "operator": ">=", "value": 15, "period": "连续3年"},
                    {"metric": "净利润增长率", "operator": ">=", "value": 10},
                ],
            },
            {
                "name": "规则B",
                "conditions": [
                    {"metric": "PE", "operator": "<=", "value": 30},
                ],
            },
        ],
        "scoring": {"规则A": 0.6, "规则B": 0.4},
    }
    config_path = tmp_path / "test_skill.yaml"
    with open(config_path, "w", encoding="utf-8") as f:
        yaml.dump(config, f, allow_unicode=True)
    yield str(config_path)


def test_load_yaml_config(create_fixture):
    skill = BaseSkill(create_fixture)
    assert skill.config["name"] == "测试策略"
    assert len(skill.config["rules"]) == 2


def test_get_rules(create_fixture):
    skill = BaseSkill(create_fixture)
    rules = skill.get_rules()
    assert len(rules) == 2
    assert rules[0]["name"] == "规则A"
    assert len(rules[0]["conditions"]) == 2


def test_get_scoring_weights(create_fixture):
    skill = BaseSkill(create_fixture)
    weights = skill.get_scoring_weights()
    assert weights["规则A"] == 0.6
    assert weights["规则B"] == 0.4
    assert abs(sum(weights.values()) - 1.0) < 1e-6


def test_to_prompt_contains_rules(create_fixture):
    skill = BaseSkill(create_fixture)
    prompt = skill.to_prompt()
    assert "测试策略" in prompt
    assert "ROE" in prompt
    assert ">=" in prompt
    assert "15" in prompt
    assert "PE" in prompt


def test_load_nonexistent_file_raises():
    with pytest.raises(FileNotFoundError):
        BaseSkill("/nonexistent/path.yaml")
