# Mac 应用程序创建指南

本指南将帮助您将视频播放器转换为 Mac 上的独立应用程序（.app 文件）。

## 方法一：使用 Automator（推荐）

### 步骤 1：打开 Automator

1. 在 Launchpad 中找到并打开 Automator
2. 选择"新建文稿"
3. 选择"应用程序"作为文稿类型

### 步骤 2：添加运行 Shell 脚本操作

1. 在左侧的操作库中，找到"实用工具"类别
2. 拖拽"运行 Shell 脚本"操作到右侧的工作区
3. 在脚本编辑器中，将以下内容粘贴到文本框中：

```bash
#!/bin/bash
# 获取当前应用程序的路径
APP_PATH=$(dirname "$(dirname "$(realpath "$0")")")

# 切换到应用程序目录
cd "$APP_PATH/Contents/Resources"

# 运行视频播放器
python3 video_player.py
```

4. 确保"传递输入"设置为"不接收输入"

### 步骤 3：添加资源文件

1. 在 Automator 中，选择"文件"→"添加文件到..."
2. 选择以下文件并添加到应用程序中：
   - video_player.py
   - config.py（如果使用带配置的版本）
   - requirements.txt

### 步骤 4：保存应用程序

1. 选择"文件"→"存储"
2. 输入应用程序名称，例如"VideoPlayer"
3. 选择保存位置（如应用程序文件夹）
4. 点击"存储"

### 步骤 5：运行应用程序

1. 找到保存的 VideoPlayer.app 文件
2. 双击运行
3. 如果出现安全提示，点击"打开"

## 方法二：使用 Platypus

Platypus 是一个专门用于将脚本转换为 Mac 应用程序的工具。

### 步骤 1：安装 Platypus

1. 访问 [Platypus 官网](https://sveinbjorn.org/platypus)
2. 下载并安装 Platypus

### 步骤 2：创建应用程序

1. 打开 Platypus
2. 在"脚本"字段中，选择 video_player.py 文件
3. 在"应用程序名称"字段中输入"VideoPlayer"
4. 在"界面类型"中选择"无界面元素"
5. 点击"创建"

## 方法三：使用 PyInstaller

PyInstaller 可以将 Python 脚本打包为独立的可执行文件。

### 步骤 1：安装 PyInstaller

```bash
pip3 install pyinstaller --break-system-packages
```

### 步骤 2：打包应用程序

```bash
# 打包为单个文件
pyinstaller --onefile --windowed video_player.py

# 或者打包为文件夹
pyinstaller --windowed video_player.py
```

### 步骤 3：运行应用程序

打包完成后，您可以在 dist 文件夹中找到生成的应用程序。

## 常见问题

### Q: 应用程序无法运行，提示缺少 Python

**解决方法：**
1. 确保已安装 Python 3.7 或更高版本
2. 在终端中运行 `python3 --version` 确认 Python 已正确安装
3. 如果使用 Automator 方法，确保脚本中的 Python 路径正确

### Q: 应用程序运行但没有界面

**解决方法：**
1. 确保使用了 `--windowed` 参数（PyInstaller 方法）
2. 确保在 Automator 中选择了"应用程序"类型
3. 检查脚本是否有语法错误

### Q: 视频无法播放

**解决方法：**
1. 确保已安装 VLC 播放器
2. 确保视频文件格式受支持
3. 检查视频文件路径是否包含中文或特殊字符

### Q: 应用程序图标显示为默认图标

**解决方法：**
1. 准备一个 .icns 格式的图标文件
2. 在 Automator 中，选择"显示包内容"
3. 将图标文件替换为 Contents/Resources/applet.icns
4. 或者使用 Platypus 的图标设置功能

## 高级设置

### 添加自定义图标

1. 准备一个 512x512 像素的 PNG 图标文件
2. 使用 [Icon Composer](https://developer.apple.com/library/archive/documentation/GraphicsAnimation/Conceptual/HighResolutionOSX/Optimizing/Optimizing.html) 或在线工具转换为 .icns 格式
3. 在 Automator 中，选择应用程序→显示包内容→Contents/Resources
4. 将 applet.icns 替换为您的自定义图标文件

### 添加启动画面

1. 准备一个 PNG 图片作为启动画面
2. 在 Automator 中，添加"显示通知"或"显示图片"操作
3. 配置启动画面的显示时间

### 签名应用程序

如果您需要将应用程序分发给其他人，建议对应用程序进行签名：

```bash
codesign --deep --force --verify --verbose --sign "Developer ID Application: Your Name" VideoPlayer.app
```

## 故障排除

### 查看应用程序日志

1. 打开"控制台"应用程序
2. 在左侧选择"系统日志查询"
3. 在搜索框中输入应用程序名称
4. 查看相关日志信息

### 重新创建应用程序

如果应用程序出现问题，尝试重新创建：
1. 删除旧的应用程序文件
2. 按照上述步骤重新创建
3. 确保所有文件都正确添加

### 检查 Python 环境

```bash
# 检查 Python 版本
python3 --version

# 检查已安装的库
pip3 list

# 检查 VLC 安装
which vlc
```

## 联系方式

如果您在创建应用程序过程中遇到问题，可以：
1. 查看本指南的常见问题部分
2. 查看项目的 README.md 和 USAGE.md 文件
3. 在终端中运行脚本查看错误信息
4. 联系开发者寻求帮助