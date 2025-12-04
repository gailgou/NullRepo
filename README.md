# 视频播放器

一个基于Python Tkinter和VLC的桌面视频播放器，支持多种视频格式播放和播放列表管理。

## 功能特性

- ✅ 支持常见视频格式：MP4、MOV、AVI、MKV、FLV、WMV、WebM等
- ✅ 支持H.264、H.265等常见编码
- ✅ 播放列表管理：从本地导入视频，点击切换播放
- ✅ 播放控制：播放、暂停、上一个、下一个
- ✅ 进度控制：拖拽进度条跳转播放位置
- ✅ 音量调节：滑块控制音量大小
- ✅ 暗黑扁平化界面：现代化UI设计，支持Mac电脑
- ✅ 视频信息显示：文件名、时长、文件大小
- ✅ 自动播放下一个视频

## 技术栈

- **Python 3.7+**：编程语言
- **Tkinter**：GUI框架
- **VLC**：视频播放引擎
- **python-vlc**：VLC Python绑定
- **Pillow**：图像处理库

## 安装步骤

### 1. 安装VLC播放器

本项目依赖VLC媒体播放器，请先下载并安装：

- **Mac**：从[VLC官网](https://www.videolan.org/vlc/index.zh.html)下载并安装
- **Windows**：从[VLC官网](https://www.videolan.org/vlc/index.zh.html)下载并安装
- **Linux**：使用包管理器安装（如`sudo apt-get install vlc`）

### 2. 安装Python依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 启动播放器

```bash
python video_player.py
```

### 导入视频

1. 点击右侧播放列表区域的"导入视频"按钮
2. 选择一个或多个视频文件
3. 视频将自动添加到播放列表

### 播放控制

- **播放/暂停**：点击中间的播放/暂停按钮
- **上一个**：点击左侧的"上一个"按钮
- **下一个**：点击右侧的"下一个"按钮
- **进度跳转**：拖拽底部的进度条到指定位置
- **音量调节**：拖拽底部的音量滑块调节音量

### 播放列表

- 点击播放列表中的任意视频即可切换播放
- 当前播放的视频会高亮显示

## 界面说明

- **左侧**：视频播放区域，显示视频画面
- **右侧**：播放列表区域，显示已导入的视频文件
- **底部**：控制区域，包含播放按钮、进度条、音量控制等

## 支持的视频格式

- **容器格式**：MP4、MOV、AVI、MKV、FLV、WMV、WebM、MPG、MPEG、TS、MTS、VOB等
- **编码格式**：H.264 (AVC)、H.265 (HEVC)、MPEG-2、MPEG-4、VP8、VP9、WMV等

## 系统要求

- **操作系统**：Mac OS X 10.10+、Windows 7+、Linux
- **Python版本**：3.7及以上
- **内存**：至少2GB RAM
- **存储空间**：至少100MB可用空间

## 常见问题

### Q: 为什么视频无法播放？

A: 请确保：
1. 已正确安装VLC播放器
2. 视频文件格式受支持
3. 视频文件未损坏

### Q: 为什么界面显示异常？

A: 请确保：
1. Python版本为3.7及以上
2. 已安装所有依赖库
3. 操作系统支持Tkinter GUI

### Q: 如何批量导入视频？

A: 在文件选择对话框中，按住Command（Mac）或Ctrl（Windows/Linux）键可以选择多个文件。

## 开发说明

### 项目结构

```
video_player.py      # 主程序文件
requirements.txt     # 依赖库列表
README.md           # 项目说明文档
```

### 主要类和方法

- **VideoPlayer**：主播放器类
  - `__init__()`：初始化播放器
  - `setup_ui()`：设置用户界面
  - `import_videos()`：导入视频文件
  - `load_video()`：加载并播放视频
  - `toggle_play_pause()`：切换播放/暂停状态
  - `play_previous()`：播放上一个视频
  - `play_next()`：播放下一个视频
  - `update_progress()`：更新播放进度
  - `seek()`：跳转播放位置
  - `set_volume()`：设置音量

## 许可证

MIT License

## 作者

Created with ❤️ using Trae AI