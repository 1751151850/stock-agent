import akshare as ak
import pandas as pd
from tools.registry import tool


@tool(
    name="get_financial_report",
    description="获取指定股票的财务报表数据，包括 ROE、净利润、营收、净利润增长率等核心指标。返回最近 N 年的数据。",
    parameters={
        "stock_code": {"type": "string", "description": "股票代码，如 600519"},
        "years": {"type": "integer", "description": "获取最近几年的数据，默认3"},
    },
)
def get_financial_report(stock_code: str, years: int = 3) -> dict:
    """获取股票财报核心指标"""
    try:
        df = ak.stock_financial_abstract_ths(symbol=stock_code, indicator="按年度")
        if df is None or df.empty:
            return {"error": f"未找到股票 {stock_code} 的财务数据"}

        df = df.head(years)

        result = {
            "stock_code": stock_code,
            "years": years,
            "data": [],
        }

        for _, row in df.iterrows():
            item = {}
            for col in df.columns:
                val = row[col]
                if pd.notna(val):
                    item[col] = val if not isinstance(val, float) else round(val, 2)
            result["data"].append(item)

        return result
    except Exception as e:
        return {"error": f"获取财报数据失败: {str(e)}"}


@tool(
    name="get_valuation",
    description="获取股票当前的估值指标，包括 PE（市盈率）、PB（市净率）等。",
    parameters={
        "stock_code": {"type": "string", "description": "股票代码，如 600519"},
    },
)
def get_valuation(stock_code: str) -> dict:
    """获取股票估值指标"""
    try:
        df = ak.stock_individual_info_em(symbol=stock_code)
        if df is None or df.empty:
            return {"error": f"未找到股票 {stock_code} 的估值数据"}

        info = {}
        for _, row in df.iterrows():
            key = row.iloc[0]
            value = row.iloc[1]
            info[key] = value

        return {
            "stock_code": stock_code,
            "info": info,
        }
    except Exception as e:
        return {"error": f"获取估值数据失败: {str(e)}"}


@tool(
    name="get_cash_flow",
    description="获取股票的现金流量数据，重点关注经营性现金流。",
    parameters={
        "stock_code": {"type": "string", "description": "股票代码，如 600519"},
        "years": {"type": "integer", "description": "获取最近几年，默认3"},
    },
)
def get_cash_flow(stock_code: str, years: int = 3) -> dict:
    """获取现金流数据"""
    try:
        df = ak.stock_financial_cash_ths(symbol=stock_code, indicator="按年度")
        if df is None or df.empty:
            return {"error": f"未找到股票 {stock_code} 的现金流数据"}

        df = df.head(years)
        result = {
            "stock_code": stock_code,
            "years": years,
            "data": [],
        }
        for _, row in df.iterrows():
            item = {}
            for col in df.columns:
                val = row[col]
                if pd.notna(val):
                    item[col] = val if not isinstance(val, float) else round(val, 2)
            result["data"].append(item)

        return result
    except Exception as e:
        return {"error": f"获取现金流数据失败: {str(e)}"}


@tool(
    name="get_stock_info",
    description="获取股票基本信息，包括股票名称、所属行业、总市值、上市时间等。",
    parameters={
        "stock_code": {"type": "string", "description": "股票代码，如 600519"},
    },
)
def get_stock_info(stock_code: str) -> dict:
    """获取股票基本信息"""
    try:
        df = ak.stock_individual_info_em(symbol=stock_code)
        if df is None or df.empty:
            return {"error": f"未找到股票 {stock_code} 的基本信息"}

        info = {}
        for _, row in df.iterrows():
            info[str(row.iloc[0])] = str(row.iloc[1])

        return {"stock_code": stock_code, "info": info}
    except Exception as e:
        return {"error": f"获取股票信息失败: {str(e)}"}
