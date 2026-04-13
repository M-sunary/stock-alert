from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QTableWidget, QTableWidgetItem, QHeaderView, QLabel)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
from database import Database
from styles import STOCK_TABLE_STYLE, PRICE_UP


class HistoryPage(QWidget):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.init_ui()
        self.load_history()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        self.setLayout(layout)
        
        # 标题
        header = QWidget()
        header_layout = QVBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(4)
        header.setLayout(header_layout)
        
        title = QLabel("☰ 提醒历史")
        title.setObjectName("page_title")
        header_layout.addWidget(title)
        
        subtitle = QLabel("查看历史提醒记录和通知状态")
        subtitle.setStyleSheet("font-size: 11px; color: #444;")
        header_layout.addWidget(subtitle)
        
        layout.addWidget(header)
        
        # 按钮和统计
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)
        
        self.btn_refresh = QPushButton("↺ 刷新")
        self.btn_refresh.setObjectName("secondary_btn")
        self.btn_refresh.setFixedHeight(36)
        self.btn_refresh.setMinimumWidth(80)
        self.btn_refresh.clicked.connect(self.load_history)
        btn_layout.addWidget(self.btn_refresh)
        
        btn_layout.addStretch()
        
        # 统计信息
        self.stats_label = QLabel("总计: 0 | 已发送: 0")
        self.stats_label.setStyleSheet("""
            font-size: 10px;
            color: #666;
            padding: 8px 12px;
            background: #0a0a0a;
            border: 1px solid #1a1a1a;
            border-radius: 2px;
        """)
        btn_layout.addWidget(self.stats_label)
        
        layout.addLayout(btn_layout)
        
        # 表格
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["时间", "代码", "名称", "信号", "价格", "量比", "状态"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table.setColumnWidth(0, 140)
        self.table.setColumnWidth(1, 80)
        self.table.setColumnWidth(2, 100)
        self.table.setColumnWidth(3, 150)
        self.table.setColumnWidth(4, 75)
        self.table.setColumnWidth(5, 75)
        self.table.setColumnWidth(6, 80)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setStyleSheet(STOCK_TABLE_STYLE)
        self.table.setMinimumHeight(400)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

    def load_history(self):
        records = self.db.get_alerts(100)
        
        self.table.setRowCount(0)
        self.table.setRowCount(len(records))
        
        sent_count = 0
        for i, r in enumerate(records):
            time_str = r.created_at.strftime("%Y-%m-%d %H:%M") if r.created_at else "-"
            time_item = QTableWidgetItem(time_str)
            time_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 0, time_item)
            
            code_item = QTableWidgetItem(r.stock_code)
            code_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 1, code_item)
            
            name_item = QTableWidgetItem(r.stock_name)
            name_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 2, name_item)
            
            signal_text = r.signal_type if r.signal_type else "-"
            signal_item = QTableWidgetItem(signal_text)
            signal_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 3, signal_item)
            
            price_text = f"{r.price:.2f}" if r.price > 0 else "-"
            price_item = QTableWidgetItem(price_text)
            price_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 4, price_item)
            
            vol_text = f"{r.volume_ratio:.1f}%" if r.volume_ratio > 0 else "-"
            vol_item = QTableWidgetItem(vol_text)
            vol_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 5, vol_item)
            
            if r.sent:
                sent_item = QTableWidgetItem("已发送 ✓")
                sent_item.setTextAlignment(Qt.AlignCenter)
                sent_item.setForeground(QColor(PRICE_UP))
                sent_count += 1
            else:
                sent_item = QTableWidgetItem("待发送")
                sent_item.setTextAlignment(Qt.AlignCenter)
                sent_item.setForeground(QColor("#f5a623"))
            self.table.setItem(i, 6, sent_item)
        
        self.stats_label.setText(f"总计: {len(records)} | 已发送: {sent_count}")