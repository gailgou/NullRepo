import os

# 应用基础配置
APP_CONFIG = {
    'app_name': '隐私日记',
    'version': '1.0.0',
    'window_size': '1000x700',
    'min_window_size': (800, 600),
    
    # 数据目录
    'data_dir': os.path.expanduser('~/Library/Application Support/PrivacyDiary'),
    'images_dir': os.path.expanduser('~/Library/Application Support/PrivacyDiary/images'),
    'backup_dir': os.path.expanduser('~/Library/Application Support/PrivacyDiary/backups'),
    
    # 加密相关
    'key_iterations': 100000,
    'salt_size': 16,
    'nonce_size': 12,
    'tag_size': 16,
}

# 数据库配置
DB_CONFIG = {
    'db_name': 'diary.db',
    'journal_mode': 'WAL',
    'synchronous': 'NORMAL',
    'foreign_keys': 'ON',
}

# 界面配置
UI_CONFIG = {
    'font_family': 'PingFang SC',
    'font_size': 12,
    'title_font_size': 16,
    'heading_font_size': 14,
    
    # 颜色配置
    'bg_color': '#FFFFFF',
    'sidebar_bg': '#F5F5F7',
    'accent_color': '#007AFF',
    'text_color': '#1D1D1F',
    'secondary_text': '#86868B',
    'border_color': '#D2D2D7',
    'hover_color': '#E8E8ED',
    'danger_color': '#FF3B30',
    'success_color': '#34C759',
}
