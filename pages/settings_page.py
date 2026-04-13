from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QCheckBox, QSpinBox,
                             QGroupBox, QFormLayout, QMessageBox)
from PyQt5.QtCore import Qt
from config import ConfigManager
from styles import STYLESHEET


class SettingsPage(QWidget):
    def __init__(self, scheduler=None):
        super().__init__()
        self.config = ConfigManager()
        self.scheduler = scheduler
        self.init_ui()
        self._update_scheduler_status()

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
        
        title = QLabel("⚙ 配置")
        title.setObjectName("page_title")
        header_layout.addWidget(title)
        
        subtitle = QLabel("飞书机器人和定时任务设置")
        subtitle.setStyleSheet("font-size: 11px; color: #444;")
        header_layout.addWidget(subtitle)
        
        layout.addWidget(header)
        
        # 飞书机器人
        feishu_group = QGroupBox("📱 飞书机器人")
        feishu_layout = QVBoxLayout()
        feishu_layout.setSpacing(12)
        
        self.webhook_input = QLineEdit()
        self.webhook_input.setPlaceholderText("https://open.feishu.cn/open-apis/bot/v2/hook/xxx")
        self.webhook_input.setText(self.config.feishu_webhook)
        self.webhook_input.setMinimumHeight(38)
        self.webhook_input.setStyleSheet("""
            QLineEdit {
                background: #0a0a0a;
                border: 1px solid #1a1a1a;
                border-radius: 2px;
                padding: 8px 12px;
                font-size: 12px;
                color: #ccc;
            }
            QLineEdit:focus {
                border-color: #f5a623;
            }
        """)
        feishu_layout.addWidget(self.webhook_input)
        
        self.btn_save_webhook = QPushButton("保存 Webhook")
        self.btn_save_webhook.setObjectName("primary_btn")
        self.btn_save_webhook.setFixedHeight(34)
        self.btn_save_webhook.setMinimumWidth(100)
        self.btn_save_webhook.clicked.connect(self.save_webhook)
        feishu_layout.addWidget(self.btn_save_webhook, 0, Qt.AlignLeft)
        
        feishu_help = QLabel("提示: 在飞书群聊中添加自定义机器人，获取 Webhook 地址")
        feishu_help.setStyleSheet("font-size: 10px; color: #444;")
        feishu_layout.addWidget(feishu_help)
        
        feishu_group.setLayout(feishu_layout)
        layout.addWidget(feishu_group)
        
        # 定时任务
        schedule_group = QGroupBox("⏰ 定时任务")
        schedule_layout = QVBoxLayout()
        schedule_layout.setSpacing(12)
        
        self.enabled_checkbox = QCheckBox("启用每日定时分析")
        self.enabled_checkbox.setStyleSheet("""
            QCheckBox {
                color: #888;
                font-size: 12px;
                spacing: 10px;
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
        """)
        self.enabled_checkbox.setChecked(self.config.enabled)
        self.enabled_checkbox.stateChanged.connect(self.toggle_scheduler)
        schedule_layout.addWidget(self.enabled_checkbox)
        
        time_row = QHBoxLayout()
        time_row.setSpacing(12)
        
        time_label = QLabel("分析时间:")
        time_label.setStyleSheet("font-size: 11px; color: #444;")
        time_row.addWidget(time_label)
        
        self.time_input = QLineEdit()
        self.time_input.setText(self.config.schedule_time)
        self.time_input.setPlaceholderText("09:35")
        self.time_input.setFixedWidth(80)
        self.time_input.setMinimumHeight(34)
        self.time_input.setStyleSheet("""
            QLineEdit {
                background: #0a0a0a;
                border: 1px solid #1a1a1a;
                border-radius: 2px;
                padding: 6px 10px;
                font-size: 12px;
                color: #ccc;
            }
        """)
        time_row.addWidget(self.time_input)
        
        self.btn_save_time = QPushButton("保存")
        self.btn_save_time.setObjectName("secondary_btn")
        self.btn_save_time.setFixedHeight(34)
        self.btn_save_time.setMinimumWidth(70)
        self.btn_save_time.clicked.connect(self.save_schedule_time)
        time_row.addWidget(self.btn_save_time)
        
        time_row.addStretch()
        schedule_layout.addLayout(time_row)
        
        self.status_label = QLabel()
        self.status_label.setStyleSheet("""
            font-size: 10px; 
            color: #444; 
            padding: 8px 12px;
            background: #0a0a0a;
            border: 1px solid #1a1a1a;
            border-radius: 2px;
        """)
        schedule_layout.addWidget(self.status_label)
        
        schedule_group.setLayout(schedule_layout)
        layout.addWidget(schedule_group)
        
        # 提醒阈值
        threshold_group = QGroupBox("📊 阈值设置")
        threshold_layout = QHBoxLayout()
        threshold_layout.setSpacing(32)
        
        # 早盘阈值
        morning_widget = QWidget()
        morning_layout = QVBoxLayout()
        morning_layout.setContentsMargins(0, 0, 0, 0)
        morning_layout.setSpacing(8)
        morning_widget.setLayout(morning_layout)
        
        morning_label = QLabel("早盘放量 >")
        morning_label.setStyleSheet("font-size: 11px; color: #444;")
        morning_layout.addWidget(morning_label)
        
        self.threshold_morning = QSpinBox()
        self.threshold_morning.setRange(0, 100)
        self.threshold_morning.setValue(int(self.config.threshold_morning))
        self.threshold_morning.setSuffix(" %")
        self.threshold_morning.setMinimumHeight(36)
        self.threshold_morning.setStyleSheet("""
            QSpinBox {
                background: #0a0a0a;
                border: 1px solid #1a1a1a;
                border-radius: 2px;
                padding: 6px 10px;
                font-size: 12px;
                color: #f5a623;
            }
        """)
        self.threshold_morning.valueChanged.connect(self._on_threshold_changed)
        morning_layout.addWidget(self.threshold_morning)
        
        morning_hint = QLabel("早盘放量 = 主力抢筹")
        morning_hint.setStyleSheet("font-size: 10px; color: #333;")
        morning_layout.addWidget(morning_hint)
        
        threshold_layout.addWidget(morning_widget)
        
        # 尾盘阈值
        closing_widget = QWidget()
        closing_layout = QVBoxLayout()
        closing_layout.setContentsMargins(0, 0, 0, 0)
        closing_layout.setSpacing(8)
        closing_widget.setLayout(closing_layout)
        
        closing_label = QLabel("尾盘放量 >")
        closing_label.setStyleSheet("font-size: 11px; color: #444;")
        closing_layout.addWidget(closing_label)
        
        self.threshold_closing = QSpinBox()
        self.threshold_closing.setRange(0, 100)
        self.threshold_closing.setValue(int(self.config.threshold_closing))
        self.threshold_closing.setSuffix(" %")
        self.threshold_closing.setMinimumHeight(36)
        self.threshold_closing.setStyleSheet("""
            QSpinBox {
                background: #0a0a0a;
                border: 1px solid #1a1a1a;
                border-radius: 2px;
                padding: 6px 10px;
                font-size: 12px;
                color: #f5a623;
            }
        """)
        self.threshold_closing.valueChanged.connect(self._on_threshold_changed)
        closing_layout.addWidget(self.threshold_closing)
        
        closing_hint = QLabel("尾盘放量 = 尾盘异动")
        closing_hint.setStyleSheet("font-size: 10px; color: #333;")
        closing_layout.addWidget(closing_hint)
        
        threshold_layout.addWidget(closing_widget)
        threshold_layout.addStretch()
        
        threshold_group.setLayout(threshold_layout)
        layout.addWidget(threshold_group)
        
        layout.addStretch()

    def _on_threshold_changed(self):
        self.config.threshold_morning = self.threshold_morning.value()
        self.config.threshold_closing = self.threshold_closing.value()
        if self.scheduler:
            self.scheduler.set_thresholds(
                self.config.threshold_morning,
                self.config.threshold_closing
            )

    def _update_scheduler_status(self):
        if self.scheduler:
            if self.scheduler.is_running():
                self.status_label.setText(f"状态: 运行中 @ {self.config.schedule_time}")
                self.status_label.setStyleSheet("""
                    font-size: 10px; 
                    color: #00c853; 
                    padding: 8px 12px;
                    background: rgba(0, 200, 83, 0.05);
                    border: 1px solid rgba(0, 200, 83, 0.2);
                    border-radius: 2px;
                """)
            else:
                self.status_label.setText("状态: 已停止")
                self.status_label.setStyleSheet("""
                    font-size: 10px; 
                    color: #444; 
                    padding: 8px 12px;
                    background: #0a0a0a;
                    border: 1px solid #1a1a1a;
                    border-radius: 2px;
                """)
        else:
            self.status_label.setText("状态: 未初始化")
            self.status_label.setStyleSheet("font-size: 10px; color: #333;")

    def save_webhook(self):
        webhook = self.webhook_input.text().strip()
        
        if not webhook:
            QMessageBox.warning(self, "错误", "请输入飞书 Webhook 地址")
            return
        
        if not webhook.startswith("https://"):
            QMessageBox.warning(self, "错误", "Webhook 必须是 HTTPS 地址")
            return
        
        if "open.feishu.cn" not in webhook:
            QMessageBox.warning(self, "错误", "请输入正确的飞书 Webhook 地址")
            return
        
        self.config.feishu_webhook = webhook
        
        try:
            from services.feishu import FeishuNotifier
            notifier = FeishuNotifier(webhook)
            test_result = notifier.test_connection()
            
            if test_result:
                QMessageBox.information(self, "成功", "Webhook 已保存并验证通过！\n测试消息已发送到飞书群聊。")
            else:
                QMessageBox.warning(self, "警告", "Webhook 已保存，但验证失败。\n请确认: 机器人已在群聊中、群聊未限制@权限")
        except Exception as e:
            QMessageBox.warning(self, "错误", f"Webhook 已保存，但验证失败: {str(e)}")

    def save_schedule_time(self):
        time_str = self.time_input.text().strip()
        if not time_str or len(time_str) != 5:
            QMessageBox.warning(self, "错误", "请输入正确的时间格式 (如 09:35)")
            return
        self.config.schedule_time = time_str
        
        if self.scheduler:
            self.scheduler.set_schedule_time(time_str)
        
        self._update_scheduler_status()
        QMessageBox.information(self, "成功", f"时间已保存: {time_str}")

    def toggle_scheduler(self, state):
        enabled = state == Qt.Checked
        self.config.enabled = enabled
        
        if not self.scheduler:
            return
        
        if enabled:
            self.scheduler.set_schedule_time(self.config.schedule_time)
            self.scheduler.set_thresholds(
                self.config.threshold_morning,
                self.config.threshold_closing
            )
            self.scheduler.start()
        else:
            self.scheduler.stop()
        
        self._update_scheduler_status()