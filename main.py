import sys
import logging
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
    QWidget, QListWidget, QListWidgetItem, QPushButton, 
    QLineEdit, QComboBox, QLabel, QMessageBox, QFrame,
    QSpacerItem, QSizePolicy, QButtonGroup, QScrollArea
)
from PyQt5.QtCore import QTimer, Qt, pyqtSignal, QObject, QSize
from PyQt5.QtGui import QClipboard, QFont, QColor, QPalette
from datetime import datetime
import json
import os

# 配置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('clipboard_manager.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# 颜色主题定义
COLORS = {
    'primary': '#6366f1',  # 主色调：靛蓝色
    'primary_hover': '#4f46e5',
    'secondary': '#10b981',  # 次要色：绿色
    'secondary_hover': '#059669',
    'danger': '#ef4444',  # 危险色：红色
    'danger_hover': '#dc2626',
    'warning': '#f59e0b',  # 警告色：橙色
    'warning_hover': '#d97706',
    'background': '#f8fafc',  # 背景色：浅灰
    'card_background': '#ffffff',  # 卡片背景：白色
    'text_primary': '#1e293b',  # 主要文字：深灰
    'text_secondary': '#64748b',  # 次要文字：中灰
    'text_light': '#94a3b8',  # 浅色文字：浅灰
    'border': '#e2e8f0',  # 边框色
    'shadow': 'rgba(0, 0, 0, 0.1)',  # 阴影色
}

# 分类颜色映射
CATEGORY_COLORS = {
    '工作': {'bg': '#dbeafe', 'text': '#1e40af', 'border': '#93c5fd'},
    '娱乐': {'bg': '#fce7f3', 'text': '#9d174d', 'border': '#f9a8d4'},
    '其他': {'bg': '#f3f4f6', 'text': '#374151', 'border': '#d1d5db'},
}

class ClipboardSignal(QObject):
    """剪贴板信号类，用于线程安全地传递剪贴板变化"""
    clipboard_changed = pyqtSignal(str)

class ClipboardManager:
    """剪贴板管理器，负责监听剪贴板变化"""
    
    def __init__(self, clipboard: QClipboard):
        self.clipboard = clipboard
        self.last_content = ""
        self.signal = ClipboardSignal()
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_clipboard)
        logger.info("剪贴板管理器初始化完成")
    
    def start_listening(self):
        """开始监听剪贴板"""
        self.timer.start(500)  # 每500ms检查一次
        logger.info("开始监听剪贴板")
    
    def stop_listening(self):
        """停止监听剪贴板"""
        self.timer.stop()
        logger.info("停止监听剪贴板")
    
    def check_clipboard(self):
        """检查剪贴板内容是否变化"""
        current_content = self.clipboard.text()
        
        if current_content and current_content != self.last_content:
            self.last_content = current_content
            logger.debug(f"检测到剪贴板内容变化: {current_content[:50]}{'...' if len(current_content) > 50 else ''}")
            self.signal.clipboard_changed.emit(current_content)

class DataStorage:
    """数据存储类，负责本地数据的保存和加载"""
    
    def __init__(self, data_file: str = "clipboard_history.json"):
        self.data_file = data_file
        self.history = []
        self.load_data()
        logger.info(f"数据存储初始化完成，数据文件: {data_file}")
    
    def load_data(self):
        """从文件加载历史记录"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
                logger.info(f"成功加载 {len(self.history)} 条历史记录")
            except Exception as e:
                logger.error(f"加载数据失败: {str(e)}")
                self.history = []
        else:
            logger.info("数据文件不存在，将创建新的历史记录")
    
    def save_data(self):
        """保存历史记录到文件"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
            logger.info(f"成功保存 {len(self.history)} 条历史记录")
        except Exception as e:
            logger.error(f"保存数据失败: {str(e)}")
    
    def add_record(self, content: str) -> dict:
        """添加新的剪贴板记录"""
        # 检查是否与最后一条记录相同
        if self.history and self.history[0]['content'] == content:
            logger.debug("内容与最后一条记录相同，跳过添加")
            return None
        
        # 创建新记录
        record = {
            'id': datetime.now().strftime('%Y%m%d%H%M%S%f'),
            'content': content,
            'summary': self._create_summary(content),
            'timestamp': datetime.now().isoformat(),
            'category': '其他'  # 默认分类
        }
        
        # 添加到历史记录开头
        self.history.insert(0, record)
        self.save_data()
        
        logger.info(f"添加新记录: {record['summary']} (ID: {record['id']})")
        return record
    
    def update_category(self, record_id: str, category: str) -> bool:
        """更新记录的分类标签"""
        for record in self.history:
            if record['id'] == record_id:
                old_category = record['category']
                record['category'] = category
                self.save_data()
                logger.info(f"更新记录分类: {record_id} 从 '{old_category}' 到 '{category}'")
                return True
        
        logger.warning(f"未找到要更新分类的记录: {record_id}")
        return False
    
    def delete_record(self, record_id: str) -> bool:
        """删除指定记录"""
        for i, record in enumerate(self.history):
            if record['id'] == record_id:
                deleted_record = self.history.pop(i)
                self.save_data()
                logger.info(f"删除记录: {deleted_record['summary']} (ID: {record_id})")
                return True
        
        logger.warning(f"未找到要删除的记录: {record_id}")
        return False
    
    def clear_all(self):
        """清空所有记录"""
        count = len(self.history)
        self.history = []
        self.save_data()
        logger.info(f"清空所有记录，共删除 {count} 条")
    
    def search_records(self, keyword: str) -> list:
        """按关键词搜索记录"""
        if not keyword:
            logger.debug("搜索关键词为空，返回所有记录")
            return self.history
        
        results = [
            record for record in self.history 
            if keyword.lower() in record['content'].lower()
        ]
        
        logger.info(f"搜索关键词 '{keyword}'，找到 {len(results)} 条匹配记录")
        return results
    
    def filter_by_category(self, category: str) -> list:
        """按分类筛选记录"""
        if category == "全部":
            logger.debug("筛选分类为'全部'，返回所有记录")
            return self.history
        
        results = [
            record for record in self.history 
            if record['category'] == category
        ]
        
        logger.info(f"按分类 '{category}' 筛选，找到 {len(results)} 条记录")
        return results
    
    def _create_summary(self, content: str, max_length: int = 50) -> str:
        """创建内容摘要"""
        # 移除换行和多余空格
        cleaned = ' '.join(content.split())
        if len(cleaned) <= max_length:
            return cleaned
        return cleaned[:max_length] + "..."

class StyledButton(QPushButton):
    """自定义样式按钮"""
    
    def __init__(self, text: str, button_type: str = 'primary', parent=None):
        super().__init__(text, parent)
        self.button_type = button_type
        self.setCursor(Qt.PointingHandCursor)
        self.init_style()
    
    def init_style(self):
        """初始化按钮样式"""
        if self.button_type == 'primary':
            bg_color = COLORS['primary']
            bg_hover = COLORS['primary_hover']
        elif self.button_type == 'secondary':
            bg_color = COLORS['secondary']
            bg_hover = COLORS['secondary_hover']
        elif self.button_type == 'danger':
            bg_color = COLORS['danger']
            bg_hover = COLORS['danger_hover']
        elif self.button_type == 'warning':
            bg_color = COLORS['warning']
            bg_hover = COLORS['warning_hover']
        else:  # default/ghost
            bg_color = COLORS['card_background']
            bg_hover = COLORS['background']
        
        text_color = 'white' if self.button_type != 'ghost' else COLORS['text_primary']
        
        # 使用%格式化避免花括号冲突
        style = """
            QPushButton {
                background-color: %s;
                color: %s;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: %s;
            }
            QPushButton:pressed {
                background-color: %s;
            }
        """ % (bg_color, text_color, bg_hover, bg_hover)
        
        self.setStyleSheet(style)

class CategoryButton(QPushButton):
    """分类标签按钮"""
    
    def __init__(self, category: str, is_selected: bool = False, parent=None):
        super().__init__(category, parent)
        self.category = category
        self.is_selected = is_selected
        self.setCursor(Qt.PointingHandCursor)
        self.setCheckable(True)
        self.setChecked(is_selected)
        self.setAttribute(Qt.WA_StyledBackground, True)  # 确保样式正确应用
        self.init_style()
    
    def init_style(self):
        """初始化分类按钮样式"""
        # 计算hover背景色
        if self.category == "全部":
            hover_bg = COLORS['primary']
        elif self.category in CATEGORY_COLORS:
            hover_bg = CATEGORY_COLORS[self.category]['bg']
        else:
            hover_bg = COLORS['background']
        
        if self.category == "全部":
            # "全部"按钮使用主色调
            if self.is_selected:
                bg_color = COLORS['primary']
                text_color = 'white'
                border_color = COLORS['primary']
            else:
                bg_color = COLORS['card_background']
                text_color = COLORS['text_primary']
                border_color = COLORS['border']
        elif self.category in CATEGORY_COLORS:
            colors = CATEGORY_COLORS[self.category]
            if self.is_selected:
                bg_color = colors['bg']
                text_color = colors['text']
                border_color = colors['border']
            else:
                bg_color = COLORS['card_background']
                text_color = COLORS['text_primary']
                border_color = COLORS['border']
        else:
            bg_color = COLORS['primary'] if self.is_selected else COLORS['card_background']
            text_color = 'white' if self.is_selected else COLORS['text_primary']
            border_color = COLORS['primary'] if self.is_selected else COLORS['border']
        
        # 使用字符串格式化而不是f-string来避免花括号冲突
        style = """
            QPushButton {
                background-color: %s;
                color: %s;
                border: 2px solid %s;
                border-radius: 18px;
                padding: 8px 20px;
                font-size: 14px;
                font-weight: 600;
                min-width: 60px;
            }
            QPushButton:hover {
                background-color: %s;
                border-color: %s;
            }
        """ % (bg_color, text_color, border_color, hover_bg, COLORS['primary'])
        
        self.setStyleSheet(style)
    
    def setSelected(self, selected: bool):
        """设置选中状态"""
        self.is_selected = selected
        self.setChecked(selected)
        self.init_style()

class ClipboardHistoryCard(QWidget):
    """剪贴板历史记录卡片"""
    
    # 定义信号
    copy_clicked = pyqtSignal(str)  # 复制按钮点击，传递record_id
    category_changed = pyqtSignal(str, str)  # 分类改变，传递record_id和category
    delete_clicked = pyqtSignal(str)  # 删除按钮点击，传递record_id
    
    def __init__(self, record: dict, parent=None):
        super().__init__(parent)
        self.record = record
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        # 设置属性确保样式表正确应用和背景透明
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setAttribute(Qt.WA_TranslucentBackground, True)  # 背景透明，避免圆角外黑色
        self.setAutoFillBackground(False)  # 不自动填充背景
        
        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)  # 移除边距，让圆角正确显示
        main_layout.setSpacing(0)
        
        # 创建内部容器，确保背景正确
        container = QWidget()
        container.setAttribute(Qt.WA_StyledBackground, True)
        container.setAutoFillBackground(True)
        
        # 内部布局
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(16, 16, 16, 16)
        container_layout.setSpacing(12)
        
        # 顶部行：时间和操作按钮
        top_layout = QHBoxLayout()
        
        # 时间标签
        time_str = datetime.fromisoformat(self.record['timestamp']).strftime('%Y-%m-%d %H:%M:%S')
        time_label = QLabel(f"⏰ {time_str}")
        # 简单样式，没有CSS选择器，可以用f-string
        time_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px;")
        top_layout.addWidget(time_label)
        
        top_layout.addStretch()
        
        # 操作按钮组
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(8)
        
        # 复制按钮
        self.copy_btn = StyledButton("📋 复制", 'primary')
        self.copy_btn.setToolTip("复制到剪贴板")
        self.copy_btn.clicked.connect(self.on_copy_clicked)
        buttons_layout.addWidget(self.copy_btn)
        
        # 分类选择下拉框
        self.category_combo = QComboBox()
        self.category_combo.addItems(['工作', '娱乐', '其他'])
        self.category_combo.setCurrentText(self.record['category'])
        self.category_combo.setToolTip("选择分类")
        self.category_combo.setCursor(Qt.PointingHandCursor)
        self.category_combo.currentIndexChanged.connect(self.on_category_changed)
        
        # 设置分类下拉框样式 - 使用%格式化
        category_colors = CATEGORY_COLORS.get(self.record['category'], CATEGORY_COLORS['其他'])
        combo_style = """
            QComboBox {
                background-color: %s;
                color: %s;
                border: 2px solid %s;
                border-radius: 16px;
                padding: 6px 16px;
                font-size: 13px;
                font-weight: 500;
                min-width: 80px;
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 8px;
            }
            QComboBox QAbstractItemView {
                background-color: %s;
                border: 1px solid %s;
                border-radius: 8px;
                selection-background-color: %s;
                selection-color: white;
            }
        """ % (
            category_colors['bg'], 
            category_colors['text'], 
            category_colors['border'],
            COLORS['card_background'],
            COLORS['border'],
            COLORS['primary']
        )
        self.category_combo.setStyleSheet(combo_style)
        buttons_layout.addWidget(self.category_combo)
        
        # 删除按钮 - 使用圆形设计
        self.delete_btn = QPushButton("🗑️")
        self.delete_btn.setToolTip("删除此记录")
        self.delete_btn.setCursor(Qt.PointingHandCursor)
        self.delete_btn.setFixedSize(36, 36)  # 正方形按钮
        # 使用%格式化
        delete_style = """
            QPushButton {
                background-color: %s;
                color: white;
                border: none;
                border-radius: 18px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: %s;
            }
            QPushButton:pressed {
                background-color: %s;
            }
        """ % (COLORS['danger'], COLORS['danger_hover'], COLORS['danger_hover'])
        self.delete_btn.setStyleSheet(delete_style)
        self.delete_btn.clicked.connect(self.on_delete_clicked)
        buttons_layout.addWidget(self.delete_btn)
        
        top_layout.addLayout(buttons_layout)
        container_layout.addLayout(top_layout)
        
        # 内容区域
        content_layout = QVBoxLayout()
        content_layout.setSpacing(8)
        
        # 完整内容标签（显示更多内容）
        # 先处理换行，让内容更易读
        display_content = self.record['content']
        # 如果内容太长，只显示前200字符
        if len(display_content) > 200:
            display_content = display_content[:200] + "\n...（点击复制查看完整内容）"
        
        content_label = QLabel(display_content)
        # 简单样式，没有CSS选择器
        content_label.setStyleSheet(f"""
            color: {COLORS['text_primary']};
            font-size: 15px;
            font-weight: 500;
            padding: 12px;
            background-color: {COLORS['background']};
            border-radius: 8px;
            border-left: 4px solid {COLORS['primary']};
        """)
        content_label.setWordWrap(True)
        content_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        content_layout.addWidget(content_label)
        
        container_layout.addLayout(content_layout)
        
        # 设置容器样式 - 使用%格式化
        container_style = """
            QWidget {
                background-color: %s;
                border: 1px solid %s;
                border-radius: 16px;
            }
            QWidget:hover {
                border-color: %s;
                background-color: %s;
            }
        """ % (
            COLORS['card_background'],
            COLORS['border'],
            COLORS['primary'],
            COLORS['card_background']
        )
        container.setStyleSheet(container_style)
        
        # 将容器添加到主布局
        main_layout.addWidget(container)
        
        # 设置最小高度
        self.setMinimumHeight(120)
    
    def on_copy_clicked(self):
        """复制按钮点击处理"""
        logger.info(f"点击复制按钮: {self.record['summary']}")
        self.copy_clicked.emit(self.record['id'])
    
    def on_category_changed(self, index: int):
        """分类改变处理"""
        new_category = self.category_combo.currentText()
        if new_category != self.record['category']:
            logger.info(f"分类改变: {self.record['id']} 从 '{self.record['category']}' 到 '{new_category}'")
            self.record['category'] = new_category
            # 更新样式 - 使用%格式化
            category_colors = CATEGORY_COLORS.get(new_category, CATEGORY_COLORS['其他'])
            combo_style = """
                QComboBox {
                    background-color: %s;
                    color: %s;
                    border: 2px solid %s;
                    border-radius: 16px;
                    padding: 6px 16px;
                    font-size: 13px;
                    font-weight: 500;
                    min-width: 80px;
                }
                QComboBox::drop-down {
                    border: none;
                    padding-right: 8px;
                }
                QComboBox QAbstractItemView {
                    background-color: %s;
                    border: 1px solid %s;
                    border-radius: 8px;
                    selection-background-color: %s;
                    selection-color: white;
                }
            """ % (
                category_colors['bg'], 
                category_colors['text'], 
                category_colors['border'],
                COLORS['card_background'],
                COLORS['border'],
                COLORS['primary']
            )
            self.category_combo.setStyleSheet(combo_style)
            self.category_changed.emit(self.record['id'], new_category)
    
    def on_delete_clicked(self):
        """删除按钮点击处理"""
        logger.info(f"点击删除按钮: {self.record['summary']}")
        self.delete_clicked.emit(self.record['id'])
    
    def get_record_id(self) -> str:
        """获取记录ID"""
        return self.record['id']
    
    def get_record(self) -> dict:
        """获取记录数据"""
        return self.record

class MainWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self):
        super().__init__()
        
        # 初始化组件
        self.data_storage = DataStorage()
        self.clipboard = QApplication.clipboard()
        self.clipboard_manager = ClipboardManager(self.clipboard)
        
        # 连接信号
        self.clipboard_manager.signal.clipboard_changed.connect(self.on_clipboard_changed)
        
        # 当前筛选状态
        self.current_category = "全部"
        self.search_keyword = ""
        
        # 初始化UI
        self.init_ui()
        
        # 开始监听剪贴板
        self.clipboard_manager.start_listening()
        
        # 加载历史记录
        self.load_history()
        
        logger.info("主窗口初始化完成")
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("📋 剪贴板历史管理工具")
        self.setGeometry(100, 100, 900, 700)
        self.setMinimumSize(700, 500)
        
        # 中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)
        
        # 顶部标题栏
        header_layout = QVBoxLayout()
        header_layout.setSpacing(12)
        
        # 标题
        title_label = QLabel("📋 剪贴板历史管理工具")
        title_label.setStyleSheet(f"""
            color: {COLORS['text_primary']};
            font-size: 28px;
            font-weight: bold;
        """)
        header_layout.addWidget(title_label)
        
        # 副标题
        subtitle_label = QLabel("自动捕获剪贴板内容，支持分类、搜索和快速复制")
        subtitle_label.setStyleSheet(f"""
            color: {COLORS['text_secondary']};
            font-size: 14px;
        """)
        header_layout.addWidget(subtitle_label)
        
        main_layout.addLayout(header_layout)
        
        # 搜索和控制栏
        control_layout = QHBoxLayout()
        control_layout.setSpacing(16)
        
        # 搜索框
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍 搜索剪贴板内容...")
        self.search_edit.textChanged.connect(self.on_search_changed)
        # 使用%格式化
        search_style = """
            QLineEdit {
                background-color: %s;
                color: %s;
                border: 2px solid %s;
                border-radius: 10px;
                padding: 12px 16px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border-color: %s;
            }
        """ % (
            COLORS['card_background'],
            COLORS['text_primary'],
            COLORS['border'],
            COLORS['primary']
        )
        self.search_edit.setStyleSheet(search_style)
        control_layout.addWidget(self.search_edit, stretch=2)
        
        # 清空按钮
        self.clear_button = StyledButton("🗑️ 清空全部", 'danger')
        self.clear_button.clicked.connect(self.on_clear_all)
        control_layout.addWidget(self.clear_button)
        
        main_layout.addLayout(control_layout)
        
        # 分类筛选栏
        category_layout = QHBoxLayout()
        category_layout.setSpacing(12)
        
        # 分类标签
        category_label = QLabel("分类筛选:")
        category_label.setStyleSheet(f"""
            color: {COLORS['text_secondary']};
            font-size: 14px;
            font-weight: 500;
        """)
        category_layout.addWidget(category_label)
        
        # 分类按钮组
        self.category_buttons = []
        categories = ["全部", "工作", "娱乐", "其他"]
        
        for i, category in enumerate(categories):
            btn = CategoryButton(category, is_selected=(i == 0))
            btn.clicked.connect(lambda checked, c=category: self.on_category_button_clicked(c))
            self.category_buttons.append(btn)
            category_layout.addWidget(btn)
        
        category_layout.addStretch()
        main_layout.addLayout(category_layout)
        
        # 历史记录区域
        history_container = QVBoxLayout()
        history_container.setSpacing(0)
        
        # 状态栏
        self.status_label = QLabel(f"共 {len(self.data_storage.history)} 条记录")
        self.status_label.setStyleSheet(f"""
            color: {COLORS['text_secondary']};
            font-size: 13px;
            padding: 8px 0;
        """)
        history_container.addWidget(self.status_label)
        
        # 滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        # 使用%格式化
        scroll_style = """
            QScrollArea {
                background-color: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background-color: %s;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background-color: %s;
                border-radius: 5px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: %s;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """ % (
            COLORS['background'],
            COLORS['text_light'],
            COLORS['text_secondary']
        )
        scroll_area.setStyleSheet(scroll_style)
        
        # 历史记录容器
        self.history_widget = QWidget()
        self.history_widget.setAttribute(Qt.WA_StyledBackground, True)
        self.history_widget.setAutoFillBackground(True)
        # 设置历史记录容器的背景色
        self.history_widget.setStyleSheet(f"background-color: {COLORS['background']};")
        
        self.history_layout = QVBoxLayout(self.history_widget)
        self.history_layout.setContentsMargins(8, 8, 8, 8)  # 添加一点边距
        self.history_layout.setSpacing(16)
        self.history_layout.addStretch()
        
        scroll_area.setWidget(self.history_widget)
        history_container.addWidget(scroll_area, stretch=1)
        
        main_layout.addLayout(history_container, stretch=1)
        
        # 设置整体样式 - 使用%格式化，确保所有组件有正确背景色
        main_style = """
            QMainWindow {
                background-color: %s;
            }
            QWidget {
                background-color: %s;
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            }
            QFrame {
                background-color: %s;
            }
            QScrollArea {
                background-color: %s;
                border: none;
            }
            QAbstractScrollArea {
                background-color: %s;
            }
            QListView {
                background-color: %s;
            }
            QListWidget {
                background-color: %s;
            }
        """ % (
            COLORS['background'],
            COLORS['background'],
            COLORS['background'],
            COLORS['background'],
            COLORS['background'],
            COLORS['background'],
            COLORS['background']
        )
        self.setStyleSheet(main_style)
        
        logger.info("UI初始化完成")
    
    def on_category_button_clicked(self, category: str):
        """分类按钮点击处理"""
        logger.info(f"分类按钮点击: {category}")
        
        # 更新按钮状态
        for btn in self.category_buttons:
            btn.setSelected(btn.category == category)
        
        # 更新当前分类
        self.current_category = category
        self.load_history()
    
    def on_clipboard_changed(self, content: str):
        """剪贴板内容变化处理"""
        logger.info(f"处理剪贴板变化事件")
        record = self.data_storage.add_record(content)
        if record:
            self.load_history()
            self.status_label.setText(f"共 {len(self.data_storage.history)} 条记录")
    
    def load_history(self):
        """加载历史记录到列表"""
        logger.debug("加载历史记录到列表")
        
        # 清除现有内容（保留最后一个stretch）
        while self.history_layout.count() > 1:
            item = self.history_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # 获取当前筛选条件
        category = self.current_category
        search_keyword = self.search_keyword
        
        # 应用筛选
        records = self.data_storage.filter_by_category(category)
        if search_keyword:
            records = [
                record for record in records 
                if search_keyword.lower() in record['content'].lower()
            ]
        
        # 添加到列表
        for record in records:
            card = ClipboardHistoryCard(record)
            card.copy_clicked.connect(self.on_card_copy_clicked)
            card.category_changed.connect(self.on_card_category_changed)
            card.delete_clicked.connect(self.on_card_delete_clicked)
            self.history_layout.insertWidget(self.history_layout.count() - 1, card)
        
        # 更新状态栏
        if search_keyword:
            self.status_label.setText(f"搜索 '{search_keyword}' 找到 {len(records)} 条记录（共 {len(self.data_storage.history)} 条）")
        elif category != "全部":
            self.status_label.setText(f"分类 '{category}' 共 {len(records)} 条记录（共 {len(self.data_storage.history)} 条）")
        else:
            self.status_label.setText(f"共 {len(self.data_storage.history)} 条记录")
        
        logger.debug(f"加载了 {len(records)} 条记录到列表")
    
    def on_search_changed(self, text: str):
        """搜索关键词变化处理"""
        logger.info(f"搜索关键词变化: '{text}'")
        self.search_keyword = text
        self.load_history()
    
    def on_category_changed(self, index: int):
        """分类筛选变化处理（保留兼容性）"""
        pass
    
    def on_card_copy_clicked(self, record_id: str):
        """卡片复制按钮点击处理"""
        # 找到对应的记录
        for record in self.data_storage.history:
            if record['id'] == record_id:
                # 复制到剪贴板
                self.clipboard.setText(record['content'])
                logger.info(f"已复制到剪贴板: {record['summary']}")
                
                # 显示提示
                QMessageBox.information(self, "提示", f"✅ 已复制到剪贴板:\n\n{record['content'][:200]}{'...' if len(record['content']) > 200 else ''}")
                return
    
    def on_card_category_changed(self, record_id: str, category: str):
        """卡片分类改变处理"""
        if self.data_storage.update_category(record_id, category):
            self.load_history()
            logger.info(f"已将记录 {record_id} 分类设置为: {category}")
    
    def on_card_delete_clicked(self, record_id: str):
        """卡片删除按钮点击处理"""
        logger.info(f"尝试删除记录: {record_id}")
        
        # 找到对应的记录用于显示
        record_to_delete = None
        for record in self.data_storage.history:
            if record['id'] == record_id:
                record_to_delete = record
                break
        
        # 确认对话框
        reply = QMessageBox.question(
            self, '确认删除', 
            f"确定要删除这条记录吗？\n\n{record_to_delete['summary'] if record_to_delete else ''}",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if self.data_storage.delete_record(record_id):
                self.load_history()
                self.status_label.setText(f"共 {len(self.data_storage.history)} 条记录")
                logger.info(f"已删除记录: {record_id}")
        else:
            logger.info("用户取消删除操作")
    
    def on_clear_all(self):
        """清空全部处理"""
        logger.info("尝试清空所有记录")
        
        # 确认对话框
        reply = QMessageBox.question(
            self, '确认清空', '确定要清空所有历史记录吗？\n\n此操作不可恢复！',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.data_storage.clear_all()
            self.load_history()
            self.status_label.setText(f"共 {len(self.data_storage.history)} 条记录")
            logger.info("已清空所有记录")
        else:
            logger.info("用户取消清空操作")
    
    def on_item_clicked(self, item):
        """列表项点击处理（保留兼容性）"""
        pass
    
    def contextMenuEvent(self, event):
        """右键菜单事件（不再使用）"""
        pass
    
    def copy_to_clipboard(self, record: dict):
        """复制到剪贴板（保留兼容性）"""
        pass
    
    def set_category(self, record_id: str, category: str):
        """设置分类（保留兼容性）"""
        pass
    
    def delete_record(self, record_id: str):
        """删除记录（保留兼容性）"""
        pass
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        logger.info("关闭应用程序")
        self.clipboard_manager.stop_listening()
        event.accept()

def main():
    """主函数"""
    logger.info("启动剪贴板历史管理工具")
    
    app = QApplication(sys.argv)
    
    # 设置应用程序属性
    app.setApplicationName("剪贴板历史管理工具")
    app.setApplicationVersion("2.0.0")
    
    # 创建并显示主窗口
    window = MainWindow()
    window.show()
    
    logger.info("应用程序初始化完成，进入事件循环")
    
    # 运行应用程序
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
