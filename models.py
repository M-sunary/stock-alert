from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Stock:
    code: str
    name: str
    enabled: bool = True
    alert_threshold: float = 30.0
    created_at: datetime = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()


@dataclass
class AlertRecord:
    id: int = None
    stock_code: str = ""
    stock_name: str = ""
    signal_type: str = ""
    message: str = ""
    price: float = 0.0
    volume_ratio: float = 0.0
    sent: bool = False
    sent_at: datetime = None
    created_at: datetime = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.sent_at is None and self.sent:
            self.sent_at = datetime.now()


@dataclass
class AnalysisResult:
    stock_code: str
    stock_name: str
    current_price: float
    change_pct: float
    volume: int
    turnover_rate: float
    morning_volume_ratio: float
    afternoon_volume_ratio: float
    closing_volume_ratio: float
    signals: list[str]
    is_opportunity: bool
    message: str
