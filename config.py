import json
import os
from pathlib import Path


class ConfigManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True

        self.config_dir = Path(__file__).parent / "data"
        self.config_dir.mkdir(exist_ok=True)
        self.config_file = self.config_dir / "config.json"
        self._load()

    def _load(self):
        if self.config_file.exists():
            with open(self.config_file, "r", encoding="utf-8") as f:
                self._config = json.load(f)
        else:
            self._config = {
                "feishu_webhook": "",
                "enabled": False,
                "schedule_time": "09:35",
                "threshold_morning": 30.0,
                "threshold_closing": 15.0,
                "stocks": []
            }

    def _save(self):
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(self._config, f, ensure_ascii=False, indent=2)

    @property
    def feishu_webhook(self) -> str:
        return self._config.get("feishu_webhook", "")

    @feishu_webhook.setter
    def feishu_webhook(self, value: str):
        self._config["feishu_webhook"] = value
        self._save()

    @property
    def enabled(self) -> bool:
        return self._config.get("enabled", False)

    @enabled.setter
    def enabled(self, value: bool):
        self._config["enabled"] = value
        self._save()

    @property
    def schedule_time(self) -> str:
        return self._config.get("schedule_time", "09:35")

    @schedule_time.setter
    def schedule_time(self, value: str):
        self._config["schedule_time"] = value
        self._save()

    @property
    def threshold_morning(self) -> float:
        return self._config.get("threshold_morning", 30.0)

    @threshold_morning.setter
    def threshold_morning(self, value: float):
        self._config["threshold_morning"] = value
        self._save()

    @property
    def threshold_closing(self) -> float:
        return self._config.get("threshold_closing", 15.0)

    @threshold_closing.setter
    def threshold_closing(self, value: float):
        self._config["threshold_closing"] = value
        self._save()

    @property
    def stocks(self) -> list:
        return self._config.get("stocks", [])

    @stocks.setter
    def stocks(self, value: list):
        self._config["stocks"] = value
        self._save()

    def add_stock(self, code: str, name: str):
        stocks = self.stocks
        for s in stocks:
            if s["code"] == code:
                return
        stocks.append({"code": code, "name": name, "enabled": True})
        self.stocks = stocks

    def remove_stock(self, code: str):
        stocks = [s for s in self.stocks if s["code"] != code]
        self.stocks = stocks

    def update_stock(self, code: str, **kwargs):
        stocks = self.stocks
        for s in stocks:
            if s["code"] == code:
                s.update(kwargs)
                break
        self.stocks = stocks
