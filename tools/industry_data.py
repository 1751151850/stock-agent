import akshare as ak
from tools.registry import tool


@tool(
    name="get_industry_stocks",
    description="获取指定行业板块的所有成分股列表，返回股票代码和名称。",
    parameters={
        "industry": {"type": "string", "description": "行业名称，如 白酒、新能源、医药"},
    },
)
def get_industry_stocks(industry: str) -> dict:
    """获取行业板块成分股"""
    try:
        df = ak.stock_board_industry_cons_em(symbol=industry)
        if df is None or df.empty:
            return {"error": f"未找到行业 '{industry}' 的成分股数据"}

        stocks = []
        for _, row in df.iterrows():
            stocks.append({
                "code": str(row.get("代码", "")),
                "name": str(row.get("名称", "")),
            })

        return {
            "industry": industry,
            "count": len(stocks),
            "stocks": stocks,
        }
    except Exception as e:
        return {"error": f"获取行业成分股失败: {str(e)}"}


@tool(
    name="get_industry_average",
    description="获取行业板块的平均估值水平（PE、PB等），用于与个股对比判断是否被低估。",
    parameters={
        "industry": {"type": "string", "description": "行业名称，如 白酒、新能源"},
    },
)
def get_industry_average(industry: str) -> dict:
    """获取行业平均估值"""
    try:
        df = ak.stock_board_industry_cons_em(symbol=industry)
        if df is None or df.empty:
            return {"error": f"未找到行业 '{industry}' 的数据"}

        pe_values = []
        pb_values = []
        for _, row in df.iterrows():
            pe = row.get("市盈率-动态")
            pb = row.get("市净率")
            if pe and float(pe) > 0:
                pe_values.append(float(pe))
            if pb and float(pb) > 0:
                pb_values.append(float(pb))

        avg_pe = round(sum(pe_values) / len(pe_values), 2) if pe_values else None
        avg_pb = round(sum(pb_values) / len(pb_values), 2) if pb_values else None

        return {
            "industry": industry,
            "avg_pe": avg_pe,
            "avg_pb": avg_pb,
            "sample_count": len(pe_values),
        }
    except Exception as e:
        return {"error": f"获取行业平均估值失败: {str(e)}"}
