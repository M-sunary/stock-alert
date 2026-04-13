import urllib.request
import json
from typing import Optional
from logger import logger


class FeishuNotifier:
    def __init__(self, webhook_url: str = ""):
        self.webhook_url = webhook_url

    def set_webhook(self, url: str):
        self.webhook_url = url

    def send(self, title: str, content: str) -> bool:
        if not self.webhook_url:
            logger.warning("飞书 Webhook 未配置")
            return False

        try:
            payload = {
                "msg_type": "interactive",
                "card": {
                    "header": {
                        "title": {
                            "tag": "plain_text",
                            "content": title
                        },
                        "template": "blue"
                    },
                    "elements": [
                        {
                            "tag": "markdown",
                            "content": content
                        }
                    ]
                }
            }

            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                self.webhook_url,
                data=data,
                headers={
                    "Content-Type": "application/json; charset=utf-8"
                },
                method="POST"
            )

            with urllib.request.urlopen(req, timeout=10) as response:
                result = json.loads(response.read().decode("utf-8"))
                if result.get("code") == 0:
                    return True
                else:
                    logger.error(f"飞书发送失败: {result}")
                    return False

        except Exception as e:
            logger.error(f"飞书通知失败: {e}")
            return False

    def send_alert(self, stock_code: str, stock_name: str, result) -> bool:
        change_symbol = "+" if result.change_pct >= 0 else ""
        
        content = f"""**{stock_name} ({stock_code})**

- 现价: {result.current_price:.2f} ({change_symbol}{result.change_pct:.2f}%)
- 成交量: {result.volume:,} 手
- 早盘量比: {result.morning_volume_ratio:.1f}%
- 尾盘量比: {result.closing_volume_ratio:.1f}%

**信号:** {', '.join(result.signals) if result.signals else '无明显信号'}

**操作建议:** {'⚠️ 关注机会' if result.is_opportunity else '观望'}
"""
        return self.send(f"📈 股票提醒 - {stock_name}", content)

    def test_connection(self) -> bool:
        return self.send("🔔 Stock Alert 测试", "✅ 飞书机器人配置成功！\n\n您将在发现股票交易机会时收到实时通知。")
