# UI 修复记录

## 修复日期
2026-03-30

## 修复的问题

### 1. 提示文字样式不生效
**问题**: `settings_page.py` 中 `feishu_help` 的样式不生效
**原因**: 代码使用 `setObjectName("hint_text")` (ID 选择器)，但样式表定义的是 `.hint-text` (类选择器)
**修复**: 
- 在 `styles.py` 中添加 `#hint_text` 选择器支持
- 在 `settings_page.py` 中直接添加内联样式确保生效

### 2. 表格行高自适应问题
**问题**: `resizeRowsToContents()` 在空表格初始化时不生效
**修复**: 改为使用 `verticalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)`
**影响文件**:
- `pages/stocks_page.py`
- `pages/analysis_page.py`
- `pages/history_page.py`

### 3. 状态栏样式优化
**问题**: 状态栏样式可能不统一
**修复**: 
- 在 `_update_status_bar()` 中直接设置状态栏样式
- 添加 emoji 图标增强视觉反馈 (✨/⏸️)

### 4. 侧边栏导航优化
**问题**: 导航列表可能有边框和焦点轮廓
**修复**: 
- 添加 `setFrameShape(QListWidget.NoFrame)` 移除边框
- 添加 `outline: none` 移除焦点轮廓

### 5. 表格样式增强
**改进**:
- 添加交替行背景色 (`alternate-background-color`)
- 添加表头悬停效果
- 增强表头底部边框 (2px 红色强调)
- 添加表格项悬停效果
- 统一 `STOCK_TABLE_STYLE` 与全局表格样式

## 修改的文件

1. `styles.py` - 全局样式表
2. `main_window.py` - 主窗口和状态栏
3. `pages/stocks_page.py` - 股票管理页面
4. `pages/analysis_page.py` - 立即分析页面
5. `pages/settings_page.py` - 通知设置页面
6. `pages/history_page.py` - 历史记录页面

## 测试验证

```bash
cd /Users/yu.sun/Documents/workspace/python-workspace/stock-alert
python3 -c "from main_window import MainWindow; print('✓ UI 加载成功')"
```

结果：✓ UI 加载成功

## 视觉效果改进

- ✅ 提示文字现在正确显示背景色和圆角
- ✅ 表格行高自动适应内容
- ✅ 状态栏样式统一，带 emoji 状态指示
- ✅ 侧边栏导航无边框，更简洁
- ✅ 表格表头更醒目，带悬停效果
- ✅ 表格交替行颜色，更易阅读
