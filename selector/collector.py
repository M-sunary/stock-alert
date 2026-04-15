#!/usr/bin/env python3
"""
涨停数据采集器 - 每日收盘后自动获取涨停股池
Usage:
    python3 collector.py              # 采集今日涨停
    python3 collector.py --date 2026-04-10  # 采集指定日期
"""

import argparse
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    import akshare as ak
except ImportError:
    print("请安装 akshare: pip install akshare")
    sys.exit(1)

from selector.db import SelectorDB


def get_trade_date(date_str: str = None) -> str:
    """获取交易日期"""
    if date_str:
        return date_str.replace("-", "")
    return datetime.now().strftime("%Y%m%d")


def fetch_limit_up_pool(date: str) -> list:
    """获取涨停股池"""
    try:
        df = ak.stock_zt_pool_em(date=date)
        if df is None or df.empty:
            return []

        stocks = []
        for _, row in df.iterrows():
            try:
                stocks.append(
                    {
                        "code": str(row.get("代码", "")),
                        "name": row.get("名称", ""),
                        "price": row.get("最新价", 0) / 10000
                        if row.get("最新价")
                        else 0,
                        "change_pct": row.get("涨跌幅", 0),
                        "amount": row.get("成交额", 0),
                        "market_cap": row.get("总市值", 0),
                        "turnover_rate": row.get("换手率", 0),
                        "first_limit_time": row.get("首次封板时间", ""),
                        "last_limit_time": row.get("最后封板时间", ""),
                        "break_times": row.get("炸板次数", 0),
                        "limit_stats": row.get("涨停统计", ""),
                        "board_count": row.get("连板数", 0),
                        "industry": row.get("所属行业", ""),
                    }
                )
            except Exception:
                continue
        return stocks
    except Exception as e:
        print(f"获取涨停股池失败: {e}")
        return []


def collect(date: str = None, dry_run: bool = False):
    """采集涨停数据"""
    trade_date = get_trade_date(date)
    print(f"采集日期: {trade_date}")

    stocks = fetch_limit_up_pool(trade_date)
    print(f"获取到 {len(stocks)} 只涨停股票")

    if dry_run:
        print("dry_run 模式，仅预览数据")
        for s in stocks[:5]:
            print(f"  {s['code']} {s['name']}")
        return

    db = SelectorDB()
    db.save_limit_up_stocks(trade_date, stocks)
    print(f"已保存 {len(stocks)} 只涨停股票到数据库")


def main():
    parser = argparse.ArgumentParser(description="涨停数据采集器")
    parser.add_argument("--date", help="指定日期 (YYYY-MM-DD)")
    parser.add_argument("--dry-run", action="store_true", help="仅预览数据")
    args = parser.parse_args()

    collect(args.date, args.dry_run)


if __name__ == "__main__":
    main()
