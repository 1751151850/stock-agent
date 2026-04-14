# skills/fundamental.py
from skills.base import BaseSkill


class FundamentalSkill(BaseSkill):
    """基本面筛选 Skill：根据 YAML 规则对股票进行评分和排序"""

    def screen(self, stock_data: dict, industry_avg_pe: float = None) -> dict:
        """
        根据规则对单只股票打分

        Args:
            stock_data: 股票数据字典，包含各项财务指标
            industry_avg_pe: 行业平均 PE，用于"行业平均"类型的比较

        Returns:
            {
                "code": "600519",
                "name": "贵州茅台",
                "score": 85.0,
                "passed": True,
                "details": {"盈利能力": {"passed": True, "score": 100}, ...}
            }
        """
        rules = self.get_rules()
        weights = self.get_scoring_weights()
        details = {}
        total_score = 0.0

        for rule in rules:
            rule_name = rule["name"]
            conditions = rule["conditions"]
            passed_conditions = 0

            for cond in conditions:
                if self._check_condition(cond, stock_data, industry_avg_pe):
                    passed_conditions += 1

            rule_score = (passed_conditions / len(conditions)) * 100 if conditions else 0
            rule_passed = passed_conditions == len(conditions)
            details[rule_name] = {"passed": rule_passed, "score": rule_score}

            weight = weights.get(rule_name, 0)
            total_score += rule_score * weight

        return {
            "code": stock_data.get("code", ""),
            "name": stock_data.get("name", ""),
            "score": round(total_score, 1),
            "passed": all(d["passed"] for d in details.values()),
            "details": details,
        }

    def rank(self, stocks: list[dict], industry_avg_pe: float = None) -> list[dict]:
        """对多只股票评分并按分数从高到低排序"""
        results = []
        for stock in stocks:
            result = self.screen(stock, industry_avg_pe)
            results.append(result)
        results.sort(key=lambda x: x["score"], reverse=True)
        return results

    def _check_condition(self, cond: dict, stock_data: dict, industry_avg_pe: float = None) -> bool:
        """检查单个条件是否满足"""
        metric = cond["metric"]
        operator = cond["operator"]
        target_value = cond["value"]
        period = cond.get("period", None)

        # 处理"行业平均"类型的目标值
        if target_value == "行业平均":
            if industry_avg_pe is None:
                return False
            target_value = industry_avg_pe

        raw_value = stock_data.get(metric)
        if raw_value is None:
            return False

        # 处理需要连续多年满足的条件
        if period and isinstance(raw_value, list):
            return all(self._compare(v, operator, target_value) for v in raw_value)

        # 单值比较
        if isinstance(raw_value, list):
            # 如果是列表但没有 period 要求，取最新值（最后一个）
            raw_value = raw_value[-1]

        return self._compare(raw_value, operator, target_value)

    @staticmethod
    def _compare(value, operator: str, target) -> bool:
        """执行比较运算"""
        try:
            value = float(value)
            target = float(target)
        except (ValueError, TypeError):
            return False

        if operator == ">=":
            return value >= target
        elif operator == ">":
            return value > target
        elif operator == "<=":
            return value <= target
        elif operator == "<":
            return value < target
        elif operator == "==":
            return value == target
        return False
