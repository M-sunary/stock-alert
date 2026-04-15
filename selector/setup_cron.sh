#!/bin/bash
# 启动选股定时任务

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR/.."

echo "配置定时任务..."

# 添加 crontab 条目
(crontab -l 2>/dev/null | grep -v "daily_selector.py"; echo "30 14 * * 1-5 /usr/bin/python3 $SCRIPT_DIR/selector/daily_selector.py >> $SCRIPT_DIR/data/logs/selector.log 2>&1") | crontab -

(crontab -l 2>/dev/null | grep -v "collector.py"; echo "30 15 * * 1-5 /usr/bin/python3 $SCRIPT_DIR/selector/collector.py >> $SCRIPT_DIR/data/logs/collector.log 2>&1") | crontab -

echo "定时任务已配置:"
crontab -l | grep -E "(daily_selector|collector)"

echo "完成！"
