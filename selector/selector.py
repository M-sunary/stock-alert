#!/usr/bin/env python3
"""
选股筛选器 - 根据条件筛选股票
使用新浪财经API获取实时行情
"""

import re
import sys
import time
import urllib.request
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).parent.parent))

from selector.db import SelectorDB


CONDITIONS = {
    "market_cap_min": 50 * 1e8,
    "market_cap_max": 200 * 1e8,
    "change_pct_min": 3.0,
    "change_pct_max": 5.0,
    "turnover_min": 5.0,
    "turnover_max": 10.0,
    "volume_ratio_min": 1.0,
}


def get_sina_symbol(code: str) -> str:
    code = re.sub(r"^(sh|sz|bj)", "", code.lower())
    if code.startswith("6"):
        return "sh" + code
    elif code.startswith(("0", "3")):
        return "sz" + code
    elif code.startswith(("8", "4")):
        return "bj" + code
    return "sh" + code


def fetch_realtime_sina(symbols: list[str]) -> dict:
    result = {}
    try:
        codes_str = ",".join(symbols)
        url = f"https://hq.sinajs.cn/list={codes_str}"

        req = urllib.request.Request(
            url,
            headers={
                "Referer": "https://finance.sina.com.cn",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            },
        )
        resp = urllib.request.urlopen(req, timeout=30)
        text = resp.read().decode("gbk")

        for line in text.strip().split("\n"):
            line = line.strip()
            if not line:
                continue

            match = re.match(r'var hq_str_(\w+)="([^"]*)"', line)
            if not match:
                continue

            symbol = match.group(1)
            data_str = match.group(2)

            if not data_str:
                continue

            fields = data_str.split(",")
            if len(fields) < 32:
                continue

            try:
                name = fields[0]
                open_price = float(fields[1]) if fields[1] else None
                pre_close = float(fields[2]) if fields[2] else None
                price = float(fields[3]) if fields[3] else None
                high = float(fields[4]) if fields[4] else None
                low = float(fields[5]) if fields[5] else None
                volume = int(float(fields[8])) if fields[8] else 0
                amount = float(fields[9]) if fields[9] else 0

                if not price or price <= 0:
                    continue

                change_amt = price - pre_close if pre_close else 0
                change_pct = (
                    (change_amt / pre_close * 100) if pre_close and pre_close > 0 else 0
                )

                result[symbol] = {
                    "code": symbol[2:],
                    "name": name,
                    "price": price,
                    "pre_close": pre_close,
                    "change_pct": change_pct,
                    "volume": volume // 100,
                    "amount": amount,
                }
            except (ValueError, IndexError):
                continue
    except Exception as e:
        print(f"新浪接口错误: {e}")

    return result


def fetch_minute_data_sina(symbol: str, count: int = 250) -> list:
    url = f"https://quotes.sina.cn/cn/api/jsonp_v2.php/var%20_{symbol}=/CN_MarketDataService.getKLineData?symbol={symbol}&scale=1&ma=no&datalen={count}"

    try:
        req = urllib.request.Request(
            url,
            headers={
                "Referer": "https://finance.sina.com.cn",
                "User-Agent": "Mozilla/5.0",
            },
        )
        resp = urllib.request.urlopen(req, timeout=15)
        text = resp.read().decode("utf-8")

        match = re.search(r"\(\[(.*)\]\)", text, re.DOTALL)
        if not match:
            return []

        data = json.loads("[" + match.group(1) + "]")
        return [
            {
                "time": item["day"],
                "open": float(item["open"]),
                "high": float(item["high"]),
                "low": float(item["low"]),
                "close": float(item["close"]),
                "volume": int(item["volume"]),
            }
            for item in data
        ]
    except Exception:
        return []


def is_above_minute_line(minute_data: list) -> bool:
    if not minute_data:
        return False

    trading_data = [d for d in minute_data if d["volume"] > 0]
    if len(trading_data) < 50:
        return False

    try:
        first_price = trading_data[0]["open"]

        for d in trading_data[10:]:
            if d["close"] < first_price:
                return False

        return True
    except (KeyError, IndexError):
        return False


def load_stock_list() -> list:
    """从本地文件加载股票列表，或使用默认列表"""
    stock_file = Path(__file__).parent.parent / "data" / "stock_list.txt"

    if stock_file.exists():
        with open(stock_file) as f:
            return [line.strip() for line in f if line.strip()]

    codes = []
    for i in range(600000, 603000):
        codes.append(str(i))
    for i in range(1, 100):
        codes.append(f"00000{i}"[-6:])
    for i in range(1, 100):
        codes.append(f"30000{i}"[-6:])
    return codes


def select_stocks(codes: list[str] = None) -> list:
    """选股筛选主函数"""
    db = SelectorDB()

    if codes is None:
        print("加载股票列表...")
        codes = load_stock_list()
        print(f"待筛选股票: {len(codes)} 只")

    recent_limit_up = db.get_recent_limit_up_codes(days=20)
    print(f"近期涨停股票: {len(recent_limit_up)} 只")

    results = []
    batch_size = 100

    for batch_start in range(0, len(codes), batch_size):
        batch_codes = codes[batch_start : batch_start + batch_size]
        print(
            f"  处理 {batch_start + 1}-{min(batch_start + batch_size, len(codes))}..."
        )

        sina_symbols = [get_sina_symbol(code) for code in batch_codes]
        realtime_cache = fetch_realtime_sina(sina_symbols)

        for code in batch_codes:
            if code in recent_limit_up:
                continue

            sina_symbol = get_sina_symbol(code)
            realtime = realtime_cache.get(sina_symbol)

            if not realtime:
                continue

            name = realtime["name"].upper()
            if "ST" in name or "*ST" in name:
                continue

            change_pct = realtime["change_pct"]

            if (
                change_pct < CONDITIONS["change_pct_min"]
                or change_pct > CONDITIONS["change_pct_max"]
            ):
                continue

            minute_data = fetch_minute_data_sina(sina_symbol)
            if minute_data:
                if not is_above_minute_line(minute_data):
                    continue
            else:
                continue

            results.append(
                {
                    "code": code,
                    "name": realtime["name"],
                    "price": realtime["price"],
                    "change_pct": change_pct,
                    "reason": "符合条件",
                }
            )

        time.sleep(1)

    return results


def main():
    import argparse

    parser = argparse.ArgumentParser(description="选股筛选器")
    parser.add_argument("--codes", nargs="*", help="指定股票代码列表")
    args = parser.parse_args()

    results = select_stocks(codes=args.codes)

    print(f"\n筛选结果: {len(results)} 只")
    for r in results[:20]:
        print(
            f"  {r['code']} {r['name']} 现价:{r['price']:.2f} 涨幅:{r['change_pct']:.2f}%"
        )


if __name__ == "__main__":
    main()
