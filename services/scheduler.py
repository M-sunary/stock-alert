import threading
import time
from datetime import datetime, timedelta
from typing import Callable, Optional
from PyQt5.QtCore import QObject, pyqtSignal


class Scheduler(QObject):
    tick_signal = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._callback: Optional[Callable] = None
        self._schedule_time = "09:35"
        self._stocks = []
        self._threshold_morning = 30.0
        self._threshold_closing = 15.0

    def set_schedule_time(self, time_str: str):
        self._schedule_time = time_str

    def set_stocks(self, stocks: list):
        self._stocks = stocks

    def set_thresholds(self, morning: float, closing: float):
        self._threshold_morning = morning
        self._threshold_closing = closing

    def set_callback(self, callback: Callable):
        self._callback = callback

    def start(self):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)

    def is_running(self) -> bool:
        return self._running

    def _run_loop(self):
        last_run_date = None
        
        while self._running:
            now = datetime.now()
            current_time = now.strftime("%H:%M")
            current_date = now.strftime("%Y-%m-%d")
            
            if current_time == self._schedule_time and last_run_date != current_date:
                last_run_date = current_date
                self.tick_signal.emit("正在执行定时任务...")
                if self._callback:
                    try:
                        self._callback()
                    except Exception as e:
                        self.tick_signal.emit(f"执行失败: {e}")
                
                time.sleep(60)
            
            time.sleep(30)
