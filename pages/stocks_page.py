from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QTableWidget, QTableWidgetItem, QHeaderView, 
                             QMessageBox, QInputDialog, QLabel)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
from config import ConfigManager
from services.analyzer import fetch_realtime_sina, get_sina_symbol
from styles import STOCK_TABLE_STYLE, PRICE_UP, PRICE_DOWN


class StocksPage(QWidget):
    def __init__(self):
        super().__init__()
        self.config = ConfigManager()
        self.init_ui()
        self.load_stocks()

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
        
        title = QLabel("◉ 股票监控")
        title.setObjectName("page_title")
        header_layout.addWidget(title)
        
        subtitle = QLabel("监控股票价格和量能信号")
        subtitle.setStyleSheet("font-size: 11px; color: #444;")
        header_layout.addWidget(subtitle)
        
        layout.addWidget(header)
        
        # 按钮区
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)
        
        self.btn_add = QPushButton("+ 添加股票")
        self.btn_add.setStyleSheet("""
            QPushButton {
                background: #1a1a1a;
                color: #f5a623;
                border: 1px solid #f5a623;
                border-radius: 2px;
                padding: 8px 14px;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #252525;
                border-color: #ffb733;
            }
        """)
        self.btn_add.setFixedHeight(36)
        self.btn_add.setMinimumWidth(90)
        self.btn_add.clicked.connect(self.add_stock)
        btn_layout.addWidget(self.btn_add)
        
        self.btn_refresh = QPushButton("↺ 刷新行情")
        self.btn_refresh.setObjectName("secondary_btn")
        self.btn_refresh.setFixedHeight(36)
        self.btn_refresh.setMinimumWidth(90)
        self.btn_refresh.clicked.connect(self.refresh_prices)
        btn_layout.addWidget(self.btn_refresh)
        
        btn_layout.addStretch()
        
        # 统计信息
        self.stats_label = QLabel("监控: 0 只")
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
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["代码", "名称", "现价", "涨跌", "操作"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table.setColumnWidth(0, 90)
        self.table.setColumnWidth(1, 120)
        self.table.setColumnWidth(2, 80)
        self.table.setColumnWidth(3, 80)
        self.table.setColumnWidth(4, 70)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setObjectName("stock_table")
        self.table.setStyleSheet(STOCK_TABLE_STYLE)
        self.table.setMinimumHeight(320)
        self.table.verticalHeader().setVisible(False)
        self.table.setColumnWidth(4, 70)
        layout.addWidget(self.table)
        
        # 底部说明
        note = QLabel("阈值: 早盘放量 > 30% | 尾盘放量 > 15%")
        note.setStyleSheet("""
            font-size: 10px; 
            color: #444; 
            padding: 8px;
            background: #0a0a0a;
            border-radius: 2px;
        """)
        layout.addWidget(note)

    def load_stocks(self):
        stocks = self.config.stocks
        self.table.setRowCount(len(stocks))
        self.stats_label.setText(f"监控: {len(stocks)} 只")
        
        for i, stock in enumerate(stocks):
            self.table.setItem(i, 0, QTableWidgetItem(stock.get("code", "")))
            self.table.item(i, 0).setTextAlignment(Qt.AlignCenter)
            
            self.table.setItem(i, 1, QTableWidgetItem(stock.get("name", "")))
            
            price_item = QTableWidgetItem("--")
            price_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 2, price_item)
            
            change_item = QTableWidgetItem("--")
            change_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 3, change_item)
            
            btn = QPushButton("删除")
            btn.setStyleSheet("""
                QPushButton {
                    min-width: 50px;
                    background: transparent;
                    color: #ff5252;
                    border: 1px solid #3a2020;
                    border-radius: 2px;
                    padding: 4px 8px;
                    font-size: 11px;
                }
                QPushButton:hover {
                    background: rgba(255, 82, 82, 0.1);
                }
            """)
            btn.setMinimumWidth(50)
            btn.setMinimumHeight(24)
            btn.clicked.connect(lambda checked, c=stock.get("code"): self.remove_stock_by_code(c))
            self.table.setCellWidget(i, 4, btn)

    def add_stock(self):
        code, ok = QInputDialog.getText(
            self, 
            "添加股票", 
            "输入股票代码 (如 600789, 002130):"
        )
        if not ok or not code:
            return
        
        code = code.strip()
        if len(code) != 6 or not code.isdigit():
            QMessageBox.warning(self, "错误", "请输入6位数字股票代码")
            return
        
        for existing in self.config.stocks:
            if existing.get("code") == code:
                QMessageBox.warning(self, "提示", f"股票 {code} 已存在")
                return
        
        try:
            sina_symbol = get_sina_symbol(code)
            realtime = fetch_realtime_sina([sina_symbol])
            
            if sina_symbol not in realtime:
                QMessageBox.warning(self, "错误", "无法获取股票信息，请检查代码或网络")
                return
            
            name = realtime[sina_symbol]["name"]
            self.config.add_stock(code, name)
            self.load_stocks()
            self.refresh_prices()
            QMessageBox.information(self, "成功", f"已添加 {name} ({code})")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"添加失败: {str(e)}")

    def remove_stock(self):
        row = self.table.currentRow()
        if row >= 0:
            code = self.table.item(row, 0).text()
            self.config.remove_stock(code)
            self.load_stocks()

    def remove_stock_by_code(self, code: str):
        self.config.remove_stock(code)
        self.load_stocks()

    def refresh_prices(self):
        stocks = self.config.stocks
        if not stocks:
            QMessageBox.warning(self, "提示", "请先添加股票")
            return
        
        self.btn_refresh.setEnabled(False)
        self.btn_refresh.setText("刷新中...")
        
        try:
            codes = [s["code"] for s in stocks]
            symbols = [get_sina_symbol(c) for c in codes]
            realtime_data = fetch_realtime_sina(symbols)
            
            success_count = 0
            for i in range(self.table.rowCount()):
                code = self.table.item(i, 0).text()
                sina_symbol = get_sina_symbol(code)
                
                if sina_symbol in realtime_data:
                    data = realtime_data[sina_symbol]
                    
                    price_item = QTableWidgetItem(f"{data['price']:.2f}")
                    price_item.setTextAlignment(Qt.AlignCenter)
                    self.table.setItem(i, 2, price_item)
                    
                    change_pct = data["change_pct"]
                    sign = "+" if change_pct >= 0 else ""
                    change_item = QTableWidgetItem(f"{sign}{change_pct:.2f}%")
                    change_item.setTextAlignment(Qt.AlignCenter)
                    
                    color = PRICE_UP if change_pct >= 0 else PRICE_DOWN
                    change_item.setForeground(QColor(color))
                    self.table.setItem(i, 3, change_item)
                    success_count += 1
            
            if success_count == 0:
                QMessageBox.warning(self, "失败", "无法获取行情数据")
            else:
                self.stats_label.setText(f"监控: {len(stocks)} 只 | 更新: {success_count}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"刷新失败: {str(e)}")
        finally:
            self.btn_refresh.setEnabled(True)
            self.btn_refresh.setText("↺ 刷新行情")

    def resizeEvent(self, event):
        super().resizeEvent(event)