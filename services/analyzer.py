import json
import re
import urllib.request
from datetime import datetime
from typing import Optional
from models import AnalysisResult
from logger import logger


def get_sina_symbol(code: str) -> str:
    code = code.upper().replace("SH", "").replace("SZ", "").replace(".", "")
    if code.startswith("6"):
        return "sh" + code
    elif code.startswith(("0", "3")):
        return "sz" + code
    elif code.startswith(("8", "4")):
        return "bj" + code
    else:
        return "sh" + code


def fetch_realtime_sina(symbols: list[str]) -> dict:
    result = {}
    try:
        codes_str = ",".join(symbols)
        url = f"https://hq.sinajs.cn/list={codes_str}"
        
        req = urllib.request.Request(url, headers={
            "Referer": "https://finance.sina.com.cn",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        })
        resp = urllib.request.urlopen(req, timeout=10)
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
            change_pct = (change_amt / pre_close * 100) if pre_close and pre_close > 0 else 0
            
            result[symbol] = {
                "code": symbol[2:],
                "name": name,
                "price": price,
                "open": open_price,
                "pre_close": pre_close,
                "high": high,
                "low": low,
                "volume": volume // 100,
                "amount": amount,
                "change_amt": round(change_amt, 2),
                "change_pct": round(change_pct, 2),
            }
            
    except Exception as e:
        logger.error(f"获取实时行情失败: {e}")
    
    return result


def fetch_minute_data_sina(symbol: str, count: int = 250) -> list[dict]:
    url = f"https://quotes.sina.cn/cn/api/jsonp_v2.php/var%20_{symbol}=/CN_MarketDataService.getKLineData?symbol={symbol}&scale=1&ma=no&datalen={count}"
    
    try:
        req = urllib.request.Request(url, headers={
            "Referer": "https://finance.sina.com.cn",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        })
        resp = urllib.request.urlopen(req, timeout=10)
        text = resp.read().decode("utf-8")
        
        match = re.search(r"\(\[(.*)\]\)", text, re.DOTALL)
        if not match:
            return []
        
        data = json.loads("[" + match.group(1) + "]")
        result = []
        for item in data:
            result.append({
                "time": item["day"],
                "open": float(item["open"]),
                "high": float(item["high"]),
                "low": float(item["low"]),
                "close": float(item["close"]),
                "volume": int(item["volume"]),
                "amount": float(item["amount"]),
            })
        return result
        
    except Exception as e:
        logger.error(f"获取分时数据失败: {e}")
    
    return []


def analyze_minute_volume(minute_data: list[dict]) -> dict:
    if not minute_data:
        return {"error": "无分时数据"}
    
    trading_data = [
        d for d in minute_data
        if d["volume"] > 0 and "09:25" <= d["time"][-8:-3] <= "15:00"
    ]
    
    if not trading_data:
        return {"error": "无有效交易数据"}
    
    total_vol = sum(d["volume"] for d in trading_data)
    
    def period_vol(start: str, end: str) -> int:
        return sum(
            d["volume"] for d in trading_data
            if start <= d["time"][-8:-3] < end
        )
    
    open_30 = period_vol("09:30", "10:00")
    mid_am = period_vol("10:00", "11:30")
    mid_pm = period_vol("13:00", "14:30")
    close_30 = period_vol("14:30", "15:01")
    
    signals = []
    if total_vol > 0:
        if close_30 / total_vol > 0.25:
            signals.append("尾盘大幅放量")
        elif close_30 / total_vol > 0.15:
            signals.append("尾盘有一定放量")
        if open_30 / total_vol > 0.30:
            signals.append("早盘主力抢筹")
        if open_30 / total_vol > 0.40:
            signals.append("早盘强势介入")
    
    return {
        "total_volume": total_vol // 100,
        "distribution": {
            "open_30min": {
                "volume": open_30 // 100,
                "percent": round(open_30 / total_vol * 100, 1) if total_vol else 0,
            },
            "mid_am": {
                "volume": mid_am // 100,
                "percent": round(mid_am / total_vol * 100, 1) if total_vol else 0,
            },
            "mid_pm": {
                "volume": mid_pm // 100,
                "percent": round(mid_pm / total_vol * 100, 1) if total_vol else 0,
            },
            "close_30min": {
                "volume": close_30 // 100,
                "percent": round(close_30 / total_vol * 100, 1) if total_vol else 0,
            },
        },
        "signals": signals,
        "morning_ratio": round(open_30 / total_vol * 100, 1) if total_vol else 0,
        "closing_ratio": round(close_30 / total_vol * 100, 1) if total_vol else 0,
    }


def analyze_stock(code: str, threshold_morning: float = 30.0, threshold_closing: float = 15.0) -> AnalysisResult:
    sina_symbol = get_sina_symbol(code)
    
    realtime_data = fetch_realtime_sina([sina_symbol])
    realtime = realtime_data.get(sina_symbol)
    
    if not realtime:
        return AnalysisResult(
            stock_code=code,
            stock_name="未知",
            current_price=0,
            change_pct=0,
            volume=0,
            turnover_rate=0,
            morning_volume_ratio=0,
            afternoon_volume_ratio=0,
            closing_volume_ratio=0,
            signals=[],
            is_opportunity=False,
            message=f"无法获取 {code} 的行情数据"
        )
    
    minute_data = fetch_minute_data_sina(sina_symbol)
    minute_analysis = analyze_minute_volume(minute_data)
    
    if "error" in minute_analysis:
        return AnalysisResult(
            stock_code=code,
            stock_name=realtime["name"],
            current_price=realtime["price"],
            change_pct=realtime["change_pct"],
            volume=realtime["volume"],
            turnover_rate=0,
            morning_volume_ratio=0,
            afternoon_volume_ratio=0,
            closing_volume_ratio=0,
            signals=[],
            is_opportunity=False,
            message=minute_analysis["error"]
        )
    
    signals = minute_analysis.get("signals", [])
    is_opportunity = False
    
    if minute_analysis.get("morning_ratio", 0) >= threshold_morning:
        is_opportunity = True
    if minute_analysis.get("closing_ratio", 0) >= threshold_closing:
        is_opportunity = True
    
    msg_parts = [f"现价: {realtime['price']:.2f} ({realtime['change_pct']:+.2f}%)"]
    msg_parts.append(f"早盘量比: {minute_analysis.get('morning_ratio', 0):.1f}%")
    msg_parts.append(f"尾盘量比: {minute_analysis.get('closing_ratio', 0):.1f}%")
    if signals:
        msg_parts.append(" | ".join(signals))
    
    return AnalysisResult(
        stock_code=code,
        stock_name=realtime["name"],
        current_price=realtime["price"],
        change_pct=realtime["change_pct"],
        volume=realtime["volume"],
        turnover_rate=0,
        morning_volume_ratio=minute_analysis.get("morning_ratio", 0),
        afternoon_volume_ratio=minute_analysis.get("distribution", {}).get("mid_pm", {}).get("percent", 0),
        closing_volume_ratio=minute_analysis.get("closing_ratio", 0),
        signals=signals,
        is_opportunity=is_opportunity,
        message=" | ".join(msg_parts)
    )


def analyze_stocks(codes: list[str], threshold_morning: float = 30.0, threshold_closing: float = 15.0) -> list[AnalysisResult]:
    sina_symbols = [get_sina_symbol(code) for code in codes]
    realtime_cache = fetch_realtime_sina(sina_symbols)
    
    results = []
    for code in codes:
        result = analyze_stock(code, threshold_morning, threshold_closing)
        results.append(result)
    
    return results
