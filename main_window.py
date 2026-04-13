from PyQt5.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
                             QListWidget, QStackedWidget, QListWidgetItem, QLabel,
                             QSizePolicy)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont

from services.scheduler import Scheduler
from services.analyzer import analyze_stocks
from services.feishu import FeishuNotifier
from config import ConfigManager
from database import Database
from models import AlertRecord
from logger import logger
from styles import STYLESHEET


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("STOCK ALERT | 股票交易提醒")
        self.setMinimumSize(1100, 700)
        self.setStyleSheet(STYLESHEET)
        
        self.config = ConfigManager()
        self.db = Database()
        
        self.scheduler = Scheduler()
        self.scheduler.set_callback(self._on_scheduled_task)
        self.scheduler.tick_signal.connect(self._on_scheduler_tick)
        
        self.init_ui()
        self._init_scheduler()
        self._update_status_bar()

    def _update_status_bar(self):
        status_bar = self.statusBar()
        status_bar.setStyleSheet("background: #0a0a0a; color: #666; font-size: 11px;")
        
        if self.scheduler.is_running():
            status_bar.showMessage(f"定时任务: 已启动 | 每天 {self.config.schedule_time}")
        else:
            status_bar.showMessage("定时任务: 未启动")

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        central_widget.setLayout(layout)
        
        # 侧边栏
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setContentsMargins(16, 24, 16, 24)
        sidebar_layout.setSpacing(2)
        sidebar.setLayout(sidebar_layout)
        
        # 品牌区
        brand_container = QWidget()
        brand_layout = QVBoxLayout()
        brand_layout.setContentsMargins(0, 0, 0, 0)
        brand_layout.setSpacing(4)
        brand_container.setLayout(brand_layout)
        
        brand = QLabel("STOCK ALERT")
        brand.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #f5a623;
            letter-spacing: 2px;
            padding: 0 4px;
        """)
        brand_layout.addWidget(brand)
        
        brand_sub = QLabel("A股交易信号监控")
        brand_sub.setStyleSheet("""
            font-size: 9px;
            color: #444;
            letter-spacing: 0.5px;
            padding: 0 4px;
            margin-bottom: 20px;
        """)
        brand_layout.addWidget(brand_sub)
        
        sidebar_layout.addWidget(brand_container)
        
        # 分隔线
        divider = QWidget()
        divider.setFixedHeight(1)
        divider.setStyleSheet("background: #1a1a1a; margin: 8px 4px;")
        sidebar_layout.addWidget(divider)
        
        # 导航列表
        self.nav_list = QListWidget()
        self.nav_list.setObjectName("nav_list")
        self.nav_list.setFrameShape(QListWidget.NoFrame)
        self.nav_list.setStyleSheet("""
            QListWidget {
                border: none;
                background: transparent;
                outline: none;
            }
            QListWidget::item {
                padding: 12px 16px;
                border-radius: 3px;
                color: #666;
                font-size: 12px;
                margin: 2px 0;
            }
            QListWidget::item:selected {
                background: rgba(245, 166, 35, 0.1);
                color: #f5a623;
                border-left: 2px solid #f5a623;
            }
            QListWidget::item:hover {
                background: rgba(255,255,255,0.03);
                color: #888;
            }
        """)
        
        pages = [
            ("◉ 股票管理", 0),
            ("▶ 立即分析", 1),
            ("⚙ 设置", 2),
            ("☰ 历史记录", 3),
        ]
        
        for title, idx in pages:
            item = QListWidgetItem(title)
            item.setSizeHint(QSize(188, 42))
            self.nav_list.addItem(item)
        
        self.nav_list.currentRowChanged.connect(self._on_nav_changed)
        sidebar_layout.addWidget(self.nav_list)
        
        # 侧边栏底部 - 状态
        sidebar_spacer = QWidget()
        sidebar_spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        sidebar_layout.addWidget(sidebar_spacer)
        
        self.scheduler_status = QLabel("定时任务: 未启动")
        self.scheduler_status.setStyleSheet("""
            font-size: 10px;
            color: #444;
            padding: 10px 12px;
            background: #0a0a0a;
            border: 1px solid #1a1a1a;
            border-radius: 3px;
        """)
        sidebar_layout.addWidget(self.scheduler_status)
        
        # 内容区
        self.pages = QStackedWidget()
        self.pages.setObjectName("content_area")
        
        layout.addWidget(sidebar)
        layout.addWidget(self.pages, 1)
        
        self.setup_pages()
        
        self.nav_list.setCurrentRow(0)

    def _on_nav_changed(self, index):
        self.pages.setCurrentIndex(index)

    def setup_pages(self):
        from pages.stocks_page import StocksPage
        from pages.analysis_page import AnalysisPage
        from pages.settings_page import SettingsPage
        from pages.history_page import HistoryPage
        
        self.stocks_page = StocksPage()
        self.analysis_page = AnalysisPage()
        self.settings_page = SettingsPage(self.scheduler)
        self.history_page = HistoryPage()
        
        self.pages.addWidget(self.stocks_page)
        self.pages.addWidget(self.analysis_page)
        self.pages.addWidget(self.settings_page)
        self.pages.addWidget(self.history_page)

    def _init_scheduler(self):
        if self.config.enabled:
            logger.info(f"启动定时任务: {self.config.schedule_time}")
            self.scheduler.set_schedule_time(self.config.schedule_time)
            self.scheduler.set_thresholds(
                self.config.threshold_morning,
                self.config.threshold_closing
            )
            self.scheduler.start()
            self._update_scheduler_ui(True)

    def _update_scheduler_ui(self, running: bool):
        if running:
            self.scheduler_status.setText(f"运行中 @ {self.config.schedule_time}")
            self.scheduler_status.setStyleSheet("""
                font-size: 10px;
                color: #00c853;
                padding: 10px 12px;
                background: rgba(0, 200, 83, 0.05);
                border: 1px solid rgba(0, 200, 83, 0.2);
                border-radius: 3px;
            """)
        else:
            self.scheduler_status.setText("定时任务: 未启动")
            self.scheduler_status.setStyleSheet("""
                font-size: 10px;
                color: #444;
                padding: 10px 12px;
                background: #0a0a0a;
                border: 1px solid #1a1a1a;
                border-radius: 3px;
            """)
        self._update_status_bar()

    def _on_scheduler_tick(self, message: str):
        logger.info(f"[Scheduler] {message}")

    def _on_scheduled_task(self):
        logger.info("开始执行定时任务...")
        
        stocks = self.config.stocks
        if not stocks:
            logger.warning("无监控股票，跳过")
            return
        
        codes = [s["code"] for s in stocks]
        logger.info(f"分析股票: {codes}")
        
        results = analyze_stocks(codes, self.config.threshold_morning, self.config.threshold_closing)
        
        opportunities = [r for r in results if r.is_opportunity]
        
        for r in opportunities:
            record = AlertRecord(
                stock_code=r.stock_code,
                stock_name=r.stock_name,
                signal_type=", ".join(r.signals) if r.signals else "无",
                message=r.message,
                price=r.current_price,
                volume_ratio=r.morning_volume_ratio,
                sent=False
            )
            alert_id = self.db.add_alert(record)
            
            webhook = self.config.feishu_webhook
            if webhook:
                feishu = FeishuNotifier(webhook)
                if feishu.send_alert(r.stock_code, r.stock_name, r):
                    self.db.mark_sent(alert_id)
                    logger.info(f"已发送飞书通知: {r.stock_name}")
            else:
                logger.warning(f"未配置飞书 Webhook，跳过通知: {r.stock_name}")
        
        logger.info(f"定时任务完成，发现 {len(opportunities)} 个机会")

    def closeEvent(self, event):
        if self.scheduler.is_running():
            self.scheduler.stop()
            logger.info("定时任务已停止")
        event.accept()