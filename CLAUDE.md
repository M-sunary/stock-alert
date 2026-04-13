# Stock Alert - 股票交易提醒工具

基于 A股实时行情分析 (a-stock-analysis) 的 PyQt5 桌面应用。

## 功能特性

- **股票管理** - 添加/删除监控股票，实时行情显示
- **分时量能分析** - 复用 a-stock-analysis，分析早盘/尾盘放量
- **飞书通知** - 发现介入机会时自动发送飞书卡片消息
- **定时任务** - 每日早盘自动分析并通知
- **历史记录** - 保存所有提醒记录

## 启动

```bash
cd /Users/yu.sun/Documents/workspace/python-workspace/stock-alert
pip install -r requirements.txt
python3 main.py
```

## 介入信号判断

- **早盘放量 >30%**: 主力早盘抢筹
- **尾盘放量 >15%**: 尾盘异动

## 配置

- 飞书机器人 Webhook URL
- 分析时间 (默认 09:35)
- 提醒阈值 (早盘/尾盘放量比例)

## 数据

- `data/config.json` - 配置存储
- `data/alerts.db` - SQLite 历史记录
- `data/logs/app.log` - 运行日志
