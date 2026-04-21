import sys
import logging
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
    QWidget, QListWidget, QListWidgetItem, QPushButton, 
    QLineEdit, QComboBox, QLabel, QMessageBox, QSplitter
)
from PyQt5.QtCore import QTimer, Qt, pyqtSignal, QObject
from PyQt5.QtGui import QClipboard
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
    
    def _create_summary(self, content: str, max_length: int = 30) -> str:
        """创建内容摘要"""
        # 移除换行和多余空格
        cleaned = ' '.join(content.split())
        if len(cleaned) <= max_length:
            return cleaned
        return cleaned[:max_length] + "..."

class ClipboardHistoryItem(QWidget):
    """剪贴板历史记录项控件"""
    
    def __init__(self, record: dict, parent=None):
        super().__init__(parent)
        self.record = record
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        
        # 第一行：时间和分类
        top_layout = QHBoxLayout()
        
        # 时间标签
        time_str = datetime.fromisoformat(self.record['timestamp']).strftime('%Y-%m-%d %H:%M:%S')
        time_label = QLabel(f"⏰ {time_str}")
        time_label.setStyleSheet("color: #666; font-size: 12px;")
        top_layout.addWidget(time_label)
        
        # 分类标签
        category_label = QLabel(f"🏷️ {self.record['category']}")
        category_label.setStyleSheet("""
            background-color: #e0e0e0;
            color: #333;
            padding: 2px 8px;
            border-radius: 10px;
            font-size: 12px;
        """)
        top_layout.addWidget(category_label)
        
        top_layout.addStretch()
        layout.addLayout(top_layout)
        
        # 第二行：内容摘要
        content_label = QLabel(self.record['summary'])
        content_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        content_label.setWordWrap(True)
        layout.addWidget(content_label)
        
        # 设置样式
        self.setStyleSheet("""
            ClipboardHistoryItem {
                background-color: #f9f9f9;
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 10px;
                margin: 5px;
            }
            ClipboardHistoryItem:hover {
                background-color: #f0f0f0;
                border-color: #ccc;
            }
        """)
    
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
        
        # 初始化UI
        self.init_ui()
        
        # 开始监听剪贴板
        self.clipboard_manager.start_listening()
        
        # 加载历史记录
        self.load_history()
        
        logger.info("主窗口初始化完成")
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("剪贴板历史管理工具")
        self.setGeometry(100, 100, 800, 600)
        
        # 中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        
        # 顶部控制栏
        top_layout = QHBoxLayout()
        
        # 搜索框
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍 搜索关键词...")
        self.search_edit.textChanged.connect(self.on_search_changed)
        top_layout.addWidget(self.search_edit)
        
        # 分类筛选
        self.category_combo = QComboBox()
        self.category_combo.addItems(["全部", "工作", "娱乐", "其他"])
        self.category_combo.currentIndexChanged.connect(self.on_category_changed)
        top_layout.addWidget(QLabel("分类:"))
        top_layout.addWidget(self.category_combo)
        
        # 清空按钮
        self.clear_button = QPushButton("🗑️ 清空全部")
        self.clear_button.clicked.connect(self.on_clear_all)
        top_layout.addWidget(self.clear_button)
        
        main_layout.addLayout(top_layout)
        
        # 历史记录列表
        self.history_list = QListWidget()
        self.history_list.itemClicked.connect(self.on_item_clicked)
        main_layout.addWidget(self.history_list)
        
        # 底部状态栏
        self.status_label = QLabel(f"共 {len(self.data_storage.history)} 条记录")
        main_layout.addWidget(self.status_label)
        
        # 设置样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QLineEdit, QComboBox, QPushButton {
                padding: 8px;
                border: 1px solid #ccc;
                border-radius: 4px;
                font-size: 14px;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QListWidget {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            QListWidget::item {
                padding: 5px;
            }
            QLabel {
                font-size: 14px;
            }
        """)
        
        logger.info("UI初始化完成")
    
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
        self.history_list.clear()
        
        # 获取当前筛选条件
        category = self.category_combo.currentText()
        search_keyword = self.search_edit.text()
        
        # 应用筛选
        records = self.data_storage.filter_by_category(category)
        if search_keyword:
            records = [
                record for record in records 
                if search_keyword.lower() in record['content'].lower()
            ]
        
        # 添加到列表
        for record in records:
            item = QListWidgetItem(self.history_list)
            item_widget = ClipboardHistoryItem(record)
            item.setSizeHint(item_widget.sizeHint())
            self.history_list.setItemWidget(item, item_widget)
        
        logger.debug(f"加载了 {len(records)} 条记录到列表")
    
    def on_search_changed(self, text: str):
        """搜索关键词变化处理"""
        logger.info(f"搜索关键词变化: '{text}'")
        self.load_history()
    
    def on_category_changed(self, index: int):
        """分类筛选变化处理"""
        category = self.category_combo.currentText()
        logger.info(f"分类筛选变化: '{category}'")
        self.load_history()
    
    def on_item_clicked(self, item: QListWidgetItem):
        """列表项点击处理"""
        item_widget = self.history_list.itemWidget(item)
        if item_widget:
            record = item_widget.get_record()
            logger.info(f"点击记录: {record['summary']} (ID: {record['id']})")
            
            # 复制到剪贴板
            self.clipboard.setText(record['content'])
            logger.info(f"已复制到剪贴板: {record['summary']}")
            
            # 显示提示
            QMessageBox.information(self, "提示", f"已复制到剪贴板:\n{record['content'][:100]}{'...' if len(record['content']) > 100 else ''}")
    
    def on_clear_all(self):
        """清空全部处理"""
        logger.info("尝试清空所有记录")
        
        # 确认对话框
        reply = QMessageBox.question(
            self, '确认', '确定要清空所有历史记录吗？',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.data_storage.clear_all()
            self.load_history()
            self.status_label.setText(f"共 {len(self.data_storage.history)} 条记录")
            logger.info("已清空所有记录")
        else:
            logger.info("用户取消清空操作")
    
    def contextMenuEvent(self, event):
        """右键菜单事件"""
        # 获取点击的项
        item = self.history_list.itemAt(self.history_list.mapFromGlobal(event.globalPos()))
        if item:
            item_widget = self.history_list.itemWidget(item)
            if item_widget:
                record = item_widget.get_record()
                logger.debug(f"右键菜单: {record['summary']}")
                
                # 创建菜单
                from PyQt5.QtWidgets import QMenu
                menu = QMenu(self)
                
                # 复制到剪贴板
                copy_action = menu.addAction("📋 复制到剪贴板")
                copy_action.triggered.connect(lambda: self.copy_to_clipboard(record))
                
                # 分类子菜单
                category_menu = menu.addMenu("🏷️ 设置分类")
                for category in ["工作", "娱乐", "其他"]:
                    action = category_menu.addAction(category)
                    action.triggered.connect(
                        lambda checked, c=category: self.set_category(record['id'], c)
                    )
                
                # 删除操作
                delete_action = menu.addAction("🗑️ 删除此记录")
                delete_action.triggered.connect(lambda: self.delete_record(record['id']))
                
                # 显示菜单
                menu.exec_(event.globalPos())
    
    def copy_to_clipboard(self, record: dict):
        """复制到剪贴板"""
        self.clipboard.setText(record['content'])
        logger.info(f"已复制到剪贴板: {record['summary']}")
        QMessageBox.information(self, "提示", f"已复制到剪贴板:\n{record['content'][:100]}{'...' if len(record['content']) > 100 else ''}")
    
    def set_category(self, record_id: str, category: str):
        """设置分类"""
        if self.data_storage.update_category(record_id, category):
            self.load_history()
            logger.info(f"已将记录 {record_id} 分类设置为: {category}")
    
    def delete_record(self, record_id: str):
        """删除记录"""
        logger.info(f"尝试删除记录: {record_id}")
        
        # 确认对话框
        reply = QMessageBox.question(
            self, '确认', '确定要删除这条记录吗？',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if self.data_storage.delete_record(record_id):
                self.load_history()
                self.status_label.setText(f"共 {len(self.data_storage.history)} 条记录")
                logger.info(f"已删除记录: {record_id}")
        else:
            logger.info("用户取消删除操作")
    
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
    app.setApplicationVersion("1.0.0")
    
    # 创建并显示主窗口
    window = MainWindow()
    window.show()
    
    logger.info("应用程序初始化完成，进入事件循环")
    
    # 运行应用程序
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
