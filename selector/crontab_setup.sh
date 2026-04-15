#!/bin/bash
# 每日选股定时任务配置
# 运行: crontab -e 并添加以下行:

# 每日14:30运行选股脚本
# 30 14 * * 1-5 /usr/bin/python3 /Users/yu.sun/Documents/workspace/trade-workspace/stock-alert/selector/daily_selector.py >> /Users/yu.sun/Documents/workspace/trade-workspace/stock-alert/data/logs/selector.log 2>&1

# 每日15:30运行涨停数据采集（收盘后）
# 30 15 * * 1-5 /usr/bin/python3 /Users/yu.sun/Documents/workspace/trade-workspace/stock-alert/selector/collector.py >> /Users/yu.sun/Documents/workspace/trade-workspace/stock-alert/data/logs/collector.log 2>&1
