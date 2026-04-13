"""Stock Alert - 金融终端风格 (Bloomberg 风格)
深色背景配琥珀色/橙色强调，数据密集显示
"""

STYLESHEET = '''
/* === 全局样式 === */
QWidget {
    font-family: 'SF Mono', 'Monaco', 'Menlo', 'Consolas', 'Source Code Pro', monospace;
    color: #e0e0e0;
}

QMainWindow {
    background: #0d0d0d;
}

/* === 侧边栏 === */
#sidebar {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #141414, stop:1 #0a0a0a);
    border-right: 1px solid #1a1a1a;
}

/* === 页面标题 === */
#page_title {
    font-size: 20px;
    font-weight: 600;
    color: #f5a623;
    margin-bottom: 8px;
    letter-spacing: 0.5px;
}

/* === 内容区 === */
#content_area {
    background: #0d0d0d;
    border: none;
}

/* === 分组框 === */
QGroupBox {
    background: rgba(20, 20, 20, 0.6);
    border: 1px solid #1a1a1a;
    border-radius: 4px;
    padding: 16px;
    margin-top: 12px;
    font-weight: 500;
    font-size: 13px;
    color: #888;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 4px 8px;
    color: #f5a623;
    font-size: 13px;
    font-weight: 600;
}

/* === 按钮 === */
QPushButton {
    background: #1a1a1a;
    color: #ccc;
    border: 1px solid #2a2a2a;
    border-radius: 3px;
    padding: 8px 16px;
    font-size: 12px;
    font-family: 'SF Mono', monospace;
}
QPushButton:hover {
    background: #252525;
    border-color: #3a3a3a;
}
QPushButton:pressed {
    background: #0f0f0f;
}
QPushButton:disabled {
    background: #0f0f0f;
    color: #444;
    border-color: #1a1a1a;
}

QPushButton#primary_btn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #f5a623, stop:1 #d4920f);
    color: #000;
    font-weight: 600;
    border: none;
}
QPushButton#primary_btn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #ffb733, stop:1 #f5a623);
}

QPushButton#secondary_btn {
    background: #1a1a1a;
    color: #888;
    border: 1px solid #2a2a2a;
}
QPushButton#secondary_btn:hover {
    background: #252525;
    color: #ccc;
}

QPushButton#delete_btn {
    background: transparent;
    color: #e74c3c;
    border: 1px solid #3a2020;
}
QPushButton#delete_btn:hover {
    background: rgba(231, 76, 60, 0.1);
}

/* === 输入框 === */
QLineEdit, QSpinBox {
    background: #0a0a0a;
    border: 1px solid #1a1a1a;
    border-radius: 2px;
    padding: 8px 12px;
    font-size: 12px;
    color: #ccc;
    selection-background-color: rgba(245, 166, 35, 0.3);
}
QLineEdit:focus, QSpinBox:focus {
    border-color: #f5a623;
}
QLineEdit:disabled, QSpinBox:disabled {
    background: #080808;
    color: #444;
}
QLineEdit::placeholder {
    color: #444;
}

/* === 复选框 === */
QCheckBox {
    color: #888;
    font-size: 12px;
    spacing: 8px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 2px;
    border: 1px solid #2a2a2a;
    background: #0a0a0a;
}
QCheckBox::indicator:checked {
    background: #f5a623;
    border-color: #f5a623;
}
QCheckBox::indicator:hover {
    border-color: #f5a623;
}

/* === 表格 === */
QTableWidget {
    background: #0a0a0a;
    border: 1px solid #1a1a1a;
    border-radius: 4px;
    gridline-color: #1a1a1a;
    selection-background-color: rgba(245, 166, 35, 0.15);
    alternate-background-color: #0d0d0d;
}
QTableWidget::item {
    padding: 10px 12px;
    border-bottom: 1px solid #141414;
    color: #999;
    font-size: 12px;
}
QTableWidget::item:selected {
    background: rgba(245, 166, 35, 0.1);
    color: #fff;
}
QTableWidget::item:hover {
    background: rgba(245, 166, 35, 0.05);
}
QHeaderView::section {
    background: #141414;
    padding: 10px 12px;
    border: none;
    border-bottom: 2px solid #f5a623;
    color: #f5a623;
    font-weight: 600;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 1px;
}
QHeaderView::section:hover {
    background: #1a1a1a;
    color: #ffb733;
}

/* === 滚动条 === */
QScrollArea { 
    border: none; 
    background: transparent; 
}
QScrollBar:vertical {
    width: 8px; 
    background: #0a0a0a;
}
QScrollBar::handle:vertical {
    background: #2a2a2a; 
    border-radius: 4px; 
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: #3a3a3a;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0; 
    background: none;
}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}

/* === 状态栏 === */
QStatusBar {
    background: #0a0a0a;
    border-top: 1px solid #1a1a1a;
    padding: 0 16px;
    min-height: 24px;
}
QStatusBar::item {
    border: none;
}

/* === 消息提示 === */
QMessageBox {
    background: #0d0d0d;
    border: 1px solid #1a1a1a;
}
QMessageBox QLabel {
    color: #ccc;
    font-size: 12px;
}
QMessageBox QPushButton {
    background: #1a1a1a;
    color: #ccc;
    border: 1px solid #2a2a2a;
    padding: 6px 20px;
}
'''

STOCK_TABLE_STYLE = '''
QTableWidget {
    background: #0a0a0a;
    border: 1px solid #1a1a1a;
    border-radius: 4px;
    gridline-color: #141414;
    selection-background-color: rgba(245, 166, 35, 0.15);
    alternate-background-color: #0d0d0d;
}
QTableWidget::item {
    padding: 12px 10px;
    border-bottom: 1px solid #141414;
    color: #999;
    font-size: 12px;
    font-family: 'SF Mono', monospace;
}
QTableWidget::item:hover {
    background: rgba(245, 166, 35, 0.05);
}
QTableWidget::item:selected {
    background: rgba(245, 166, 35, 0.1);
    color: #fff;
}
QHeaderView::section {
    background: #141414;
    padding: 10px 12px;
    border: none;
    border-bottom: 2px solid #f5a623;
    color: #f5a623;
    font-weight: 600;
    font-size: 11px;
}
QHeaderView::section:hover {
    background: #1a1a1a;
    color: #ffb733;
}
'''

STOCK_TABLE_STYLE = '''
QTableWidget {
    background: #0a0a0a;
    border: 1px solid #1a1a1a;
    border-radius: 4px;
    gridline-color: #141414;
    selection-background-color: rgba(245, 166, 35, 0.15);
    alternate-background-color: #0d0d0d;
}
QTableWidget::item {
    padding: 12px 10px;
    border-bottom: 1px solid #141414;
    color: #999;
    font-size: 12px;
}
QTableWidget::item:hover {
    background: rgba(245, 166, 35, 0.05);
}
QTableWidget::item:selected {
    background: rgba(245, 166, 35, 0.1);
    color: #fff;
}
QHeaderView::section {
    background: #141414;
    padding: 10px 12px;
    border: none;
    border-bottom: 2px solid #f5a623;
    color: #f5a623;
    font-weight: 600;
    font-size: 11px;
}
QHeaderView::section:hover {
    background: #1a1a1a;
    color: #ffb733;
}
'''

PRICE_UP = '#00c853'    # 上涨绿色
PRICE_DOWN = '#ff5252' # 下跌红色
SIGNAL_COLOR = '#f5a623'  # 信号琥珀色