# tests/test_fundamental.py
import os
import pytest
from skills.fundamental import FundamentalSkill


YAML_PATH = os.path.join(os.path.dirname(__file__), "..", "skills", "configs", "fundamental.yaml")


@pytest.fixture
def skill():
    return FundamentalSkill(YAML_PATH)


def test_screen_stock_all_pass(skill):
    """所有指标都满足条件的股票应该通过"""
    stock_data = {
        "code": "600519",
        "name": "贵州茅台",
        "ROE": [32, 31, 30],           # 连续3年 >= 15
        "净利润增长率": 15,              # >= 10
        "PE": 25,                       # 会与行业平均比较，这里单独测试时跳过
        "PB": 2.5,                      # <= 3
        "资产负债率": 28,                # <= 60
        "经营性现金流": [100, 120, 130], # 连续3年 > 0
    }
    result = skill.screen(stock_data, industry_avg_pe=30)
    assert result["passed"] is True
    assert result["score"] > 0


def test_screen_stock_partial_fail(skill):
    """部分指标不满足的股票，得分应低于全部满足的"""
    stock_data = {
        "code": "000001",
        "name": "平安银行",
        "ROE": [12, 11, 10],           # 不满足 >= 15
        "净利润增长率": 5,              # 不满足 >= 10
        "PE": 8,
        "PB": 0.8,
        "资产负债率": 90,               # 不满足 <= 60（银行正常但规则不通过）
        "经营性现金流": [50, 60, 70],
    }
    result = skill.screen(stock_data, industry_avg_pe=10)
    assert result["score"] < 100


def test_rank_returns_sorted_list(skill):
    """rank 应按评分从高到低排序"""
    stocks = [
        {
            "code": "A", "name": "股票A",
            "ROE": [10, 10, 10], "净利润增长率": 5,
            "PE": 50, "PB": 5, "资产负债率": 70,
            "经营性现金流": [-1, 2, 3],
        },
        {
            "code": "B", "name": "股票B",
            "ROE": [20, 22, 25], "净利润增长率": 20,
            "PE": 15, "PB": 2, "资产负债率": 30,
            "经营性现金流": [100, 200, 300],
        },
    ]
    ranked = skill.rank(stocks, industry_avg_pe=25)
    assert ranked[0]["code"] == "B"
    assert ranked[0]["score"] > ranked[1]["score"]


def test_screen_returns_detail_breakdown(skill):
    """筛选结果应包含每条规则的通过情况"""
    stock_data = {
        "code": "600519", "name": "贵州茅台",
        "ROE": [32, 31, 30], "净利润增长率": 15,
        "PE": 25, "PB": 2.5, "资产负债率": 28,
        "经营性现金流": [100, 120, 130],
    }
    result = skill.screen(stock_data, industry_avg_pe=30)
    assert "details" in result
    assert "盈利能力" in result["details"]
    assert "估值合理" in result["details"]
    assert "财务健康" in result["details"]
