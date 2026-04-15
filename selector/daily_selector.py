#!/usr/bin/env python3
"""
每日定时选股脚本 - 14:30自动运行
Usage:
    python3 daily_selector.py              # 执行选股并通知
    python3 daily_selector.py --dry-run   # 仅预览不通知
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from selector.selector import select_stocks
from selector.db import SelectorDB


def send_mac_notification(title: str, message: str, subtitle: str = None):
    """发送Mac通知中心通知"""
    cmd = ["osascript", "-e", f'display notification "{message}" with title "{title}"']
    if subtitle:
        cmd.extend(["-e", f'subtitle "{subtitle}"'])

    try:
        subprocess.run(cmd, check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"通知发送失败: {e}")
        return False


def send_terminal_notifier(title: str, message: str):
    """使用 terminal-notifier 发送通知（备用）"""
    try:
        subprocess.run(
            [
                "terminal-notifier",
                "-title",
                title,
                "-message",
                message,
                "-sound",
                "default",
            ],
            check=True,
        )
        return True
    except FileNotFoundError:
        print("terminal-notifier 未安装，使用 osascript 通知")
        return send_mac_notification(title, message)
    except Exception as e:
        print(f"通知发送失败: {e}")
        return False


def format_result_message(results: list) -> str:
    """格式化选股结果消息"""
    if not results:
        return "今日无符合条件股票"

    lines = []
    for i, r in enumerate(results[:10], 1):
        lines.append(f"{i}. {r['code']} {r['name']} 涨{r['change_pct']:.1f}%")

    if len(results) > 10:
        lines.append(f"\n...还有 {len(results) - 10} 只")

    return "\n".join(lines)


def run_selector(dry_run: bool = False):
    """执行选股"""
    trade_date = datetime.now().strftime("%Y-%m-%d")
    print(f"========== 每日选股 {trade_date} ==========")

    print("开始选股筛选...")
    results = select_stocks()

    print(f"\n筛选结果: {len(results)} 只符合条件")
    for r in results:
        print(
            f"  {r['code']} {r['name']} 现价:{r['price']:.2f} 涨幅:{r['change_pct']:.2f}%"
        )

    if not results:
        message = "今日无符合条件股票"
        print(message)
        if not dry_run:
            send_mac_notification("每日选股结果", message)
        return

    message = format_result_message(results)
    print(f"\n通知内容:\n{message}")

    if dry_run:
        print("\n[dry-run] 跳过通知发送")
        return

    db = SelectorDB()
    db.save_selected_stocks(trade_date, results)

    send_mac_notification(f"每日选股 ({len(results)}只)", message)


def main():
    parser = argparse.ArgumentParser(description="每日定时选股脚本")
    parser.add_argument("--dry-run", action="store_true", help="仅预览不发送通知")
    args = parser.parse_args()

    run_selector(args.dry_run)


if __name__ == "__main__":
    main()
