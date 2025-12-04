# 视频播放器配置文件

class Config:
    """播放器配置类"""
    
    # 窗口设置
    WINDOW_TITLE = "视频播放器"
    WINDOW_WIDTH = 1200
    WINDOW_HEIGHT = 800
    
    # 颜色主题（暗黑模式）
    COLORS = {
        "background": "#1a1a1a",
        "video_background": "#000000",
        "playlist_background": "#2a2a2a",
        "text": "#ffffff",
        "button_background": "#4a4a4a",
        "button_hover": "#5a5a5a",
        "button_active": "#6a6a6a",
        "progress_trough": "#4a4a4a",
        "progress_slider": "#007acc",
        "selected_item": "#007acc",
        "border": "#4a4a4a"
    }
    
    # 字体设置
    FONTS = {
        "title": ("Arial", 12, "bold"),
        "text": ("Arial", 10),
        "button": ("Arial", 10)
    }
    
    # 支持的视频格式
    SUPPORTED_FORMATS = [
        ("视频文件", "*.mp4 *.mov *.avi *.mkv *.flv *.wmv *.webm *.mpg *.mpeg *.ts *.mts *.vob"),
        ("所有文件", "*.*")
    ]
    
    # 播放设置
    DEFAULT_VOLUME = 70
    UPDATE_INTERVAL = 100  # 进度更新间隔（毫秒）
    AUTO_PLAY_NEXT = True  # 自动播放下一个视频
    
    # 播放列表设置
    PLAYLIST_WIDTH = 300
    PLAYLIST_COLUMNS = ("文件名", "时长", "大小")
    PLAYLIST_COLUMN_WIDTHS = {"文件名": 150, "时长": 80, "大小": 70}
    
    # 控制按钮文本
    BUTTON_TEXT = {
        "play": "播放",
        "pause": "暂停",
        "previous": "上一个",
        "next": "下一个",
        "import": "导入视频",
        "volume": "音量"
    }
    
    # 时间显示格式
    TIME_FORMAT = "%M:%S"
    
    # 文件大小显示格式
    SIZE_FORMAT = "{:.2f} MB"
    
    # 提示信息
    MESSAGES = {
        "no_videos": "请先导入视频文件",
        "first_video": "已经是第一个视频",
        "last_video": "已经是最后一个视频",
        "file_not_found": "文件未找到",
        "unsupported_format": "不支持的视频格式"
    }