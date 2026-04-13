from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QTableWidget, QTableWidgetItem, QHeaderView, 
                             QLabel)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QColor
from config import ConfigManager
from services.analyzer import analyze_stocks
from services.feishu import FeishuNotifier
from models import AlertRecord
from database import Database
from styles import STOCK_TABLE_STYLE, PRICE_UP, PRICE_DOWN, SIGNAL_COLOR


class AnalysisWorker(QThread):
    finished = pyqtSignal(list)
    progress = pyqtSignal(str)
    
    def __init__(self, codes, threshold_morning, threshold_closing):
        super().__init__()
        self.codes = codes
        self.threshold_morning = threshold_morning
        self.threshold_closing = threshold_closing
    
    def run(self):
        self.progress.emit("分析中...")
        results = analyze_stocks(
            self.codes, 
            self.threshold_morning, 
            self.threshold_closing
        )
        self.finished.emit(results)


class AnalysisPage(QWidget):
    def __init__(self):
        super().__init__()
        self.config = ConfigManager()
        self.db = Database()
        self.feishu = FeishuNotifier()
        self.worker = None
        self.current_results = []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        self.setLayout(layout)
        
        # 标题区
        header = QWidget()
        header_layout = QVBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(4)
        header.setLayout(header_layout)
        
        title = QLabel("▶ 量能分析")
        title.setObjectName("page_title")
        header_layout.addWidget(title)
        
        subtitle = QLabel("分析量能比，检测交易信号")
        subtitle.setStyleSheet("font-size: 11px; color: #444;")
        header_layout.addWidget(subtitle)
        
        layout.addWidget(header)
        
        # 按钮区
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)
        
        self.btn_analyze = QPushButton("▶ 开始分析")
        self.btn_analyze.setObjectName("primary_btn")
        self.btn_analyze.setFixedHeight(40)
        self.btn_analyze.setMinimumWidth(100)
        self.btn_analyze.clicked.connect(self.start_analysis)
        btn_layout.addWidget(self.btn_analyze)
        
        self.btn_notify = QPushButton("✉ 发送飞书")
        self.btn_notify.setObjectName("secondary_btn")
        self.btn_notify.setFixedHeight(40)
        self.btn_notify.setMinimumWidth(100)
        self.btn_notify.setEnabled(False)
        self.btn_notify.clicked.connect(self.send_notifications)
        btn_layout.addWidget(self.btn_notify)
        
        btn_layout.addStretch()
        
        # 状态
        self.status_label = QLabel("状态: 等待分析")
        self.status_label.setStyleSheet("""
            font-size: 10px; 
            color: #444; 
            padding: 8px 12px;
            background: #0a0a0a;
            border: 1px solid #1a1a1a;
            border-radius: 2px;
        """)
        btn_layout.addWidget(self.status_label)
        
        layout.addLayout(btn_layout)
        
        # 表格
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(["代码", "名称", "现价", "涨跌", "早盘量比", "尾盘量比", "信号", "机会"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table.setColumnWidth(0, 80)
        self.table.setColumnWidth(1, 100)
        self.table.setColumnWidth(2, 75)
        self.table.setColumnWidth(3, 75)
        self.table.setColumnWidth(4, 85)
        self.table.setColumnWidth(5, 85)
        self.table.setColumnWidth(6, 140)
        self.table.setColumnWidth(7, 70)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setStyleSheet(STOCK_TABLE_STYLE)
        self.table.setMinimumHeight(380)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

    def start_analysis(self):
        stocks = self.config.stocks
        if not stocks:
            self.status_label.setText("错误: 请先添加股票")
            self.status_label.setStyleSheet("""
                font-size: 10px; 
                color: #ff5252; 
                padding: 8px 12px;
                background: rgba(255, 82, 82, 0.05);
                border: 1px solid rgba(255, 82, 82, 0.2);
                border-radius: 2px;
            """)
            return
        
        codes = [s["code"] for s in stocks]
        
        self.btn_analyze.setEnabled(False)
        self.status_label.setText("状态: 分析中...")
        self.status_label.setStyleSheet("""
            font-size: 10px; 
            color: #f5a623; 
            padding: 8px 12px;
            background: rgba(245, 166, 35, 0.05);
            border: 1px solid rgba(245, 166, 35, 0.2);
            border-radius: 2px;
        """)
        
        self.worker = AnalysisWorker(
            codes, 
            self.config.threshold_morning,
            self.config.threshold_closing
        )
        self.worker.progress.connect(self.status_label.setText)
        self.worker.finished.connect(self.on_analysis_finished)
        self.worker.start()

    def on_analysis_finished(self, results):
        self.current_results = results
        self.btn_analyze.setEnabled(True)
        
        self.table.setRowCount(len(results))
        
        opportunities = 0
        for i, r in enumerate(results):
            # Code
            code_item = QTableWidgetItem(r.stock_code)
            code_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 0, code_item)
            
            # Name
            name_item = QTableWidgetItem(r.stock_name)
            name_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 1, name_item)
            
            # Price
            price_item = QTableWidgetItem(f"{r.current_price:.2f}")
            price_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 2, price_item)
            
            # Change
            sign = "+" if r.change_pct >= 0 else ""
            change_item = QTableWidgetItem(f"{sign}{r.change_pct:.2f}%")
            change_item.setTextAlignment(Qt.AlignCenter)
            color = PRICE_UP if r.change_pct >= 0 else PRICE_DOWN
            change_item.setForeground(QColor(color))
            self.table.setItem(i, 3, change_item)
            
            # Morning volume ratio
            morning_item = QTableWidgetItem(f"{r.morning_volume_ratio:.1f}%")
            morning_item.setTextAlignment(Qt.AlignCenter)
            if r.morning_volume_ratio >= 30:
                morning_item.setForeground(QColor(SIGNAL_COLOR))
            self.table.setItem(i, 4, morning_item)
            
            # Closing volume ratio
            closing_item = QTableWidgetItem(f"{r.closing_volume_ratio:.1f}%")
            closing_item.setTextAlignment(Qt.AlignCenter)
            if r.closing_volume_ratio >= 15:
                closing_item.setForeground(QColor(SIGNAL_COLOR))
            self.table.setItem(i, 5, closing_item)
            
            # Signals
            signals = ", ".join(r.signals) if r.signals else "-"
            signal_item = QTableWidgetItem(signals)
            signal_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 6, signal_item)
            
            # Opportunity
            if r.is_opportunity:
                opp_item = QTableWidgetItem("⚡ 关注")
                opp_item.setTextAlignment(Qt.AlignCenter)
                opp_item.setForeground(QColor(PRICE_UP))
                self.table.setItem(i, 7, opp_item)
                
                opportunities += 1
                record = AlertRecord(
                    stock_code=r.stock_code,
                    stock_name=r.stock_name,
                    signal_type=", ".join(r.signals) if r.signals else "无",
                    message=r.message,
                    price=r.current_price,
                    volume_ratio=r.morning_volume_ratio,
                    sent=False
                )
                self.db.add_alert(record)
            else:
                opp_item = QTableWidgetItem("--")
                opp_item.setTextAlignment(Qt.AlignCenter)
                opp_item.setForeground(QColor("#444"))
                self.table.setItem(i, 7, opp_item)
        
        self.status_label.setText(f"完成: 检测到 {opportunities} 个信号")
        self.status_label.setStyleSheet("""
            font-size: 10px; 
            color: #00c853; 
            padding: 8px 12px;
            background: rgba(0, 200, 83, 0.05);
            border: 1px solid rgba(0, 200, 83, 0.2);
            border-radius: 2px;
        """)
        self.btn_notify.setEnabled(opportunities > 0)

    def send_notifications(self):
        webhook = self.config.feishu_webhook
        if not webhook:
            self.status_label.setText("错误: 请先配置飞书 Webhook")
            self.status_label.setStyleSheet("""
                font-size: 10px; 
                color: #ff5252; 
                padding: 8px 12px;
                background: rgba(255, 82, 82, 0.05);
                border: 1px solid rgba(255, 82, 82, 0.2);
                border-radius: 2px;
            """)
            return

        self.feishu.set_webhook(webhook)

        opportunities = [r for r in self.current_results if r.is_opportunity]
        sent_count = 0

        for r in opportunities:
            if self.feishu.send_alert(r.stock_code, r.stock_name, r):
                sent_count += 1
                records = self.db.get_alerts(100)
                for record in records:
                    if record.stock_code == r.stock_code and not record.sent:
                        self.db.mark_sent(record.id)
                        break

        self.status_label.setText(f"已发送: {sent_count}/{len(opportunities)} 条")
        self.status_label.setStyleSheet("""
            font-size: 10px; 
            color: #00c853; 
            padding: 8px 12px;
            background: rgba(0, 200, 83, 0.05);
            border: 1px solid rgba(0, 200, 83, 0.2);
            border-radius: 2px;
        """)
        self.btn_notify.setEnabled(False)