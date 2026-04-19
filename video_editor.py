import sys
import os
import cv2
import numpy as np
from PIL import Image
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QSlider, QFileDialog, QMessageBox, QFrame,
    QGroupBox, QGridLayout, QSpinBox, QDoubleSpinBox, QTabWidget
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QThread, QUrl
from PyQt6.QtGui import QImage, QPixmap, QIcon, QFont
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtMultimediaWidgets import QVideoWidget
from moviepy import VideoFileClip


class VideoInfo:
    def __init__(self):
        self.file_path = ""
        self.file_name = ""
        self.width = 0
        self.height = 0
        self.fps = 0.0
        self.duration = 0.0
        self.codec = ""
        self.bitrate = 0
        self.channels = 0
        self.sample_rate = 0


class VideoPlayerThread(QThread):
    frame_ready = pyqtSignal(np.ndarray)
    finished = pyqtSignal()

    def __init__(self, video_path):
        super().__init__()
        self.video_path = video_path
        self.cap = None
        self.is_playing = False
        self.is_paused = False
        self.current_frame = 0
        self.fps = 30.0
        self.total_frames = 0

    def run(self):
        self.cap = cv2.VideoCapture(self.video_path)
        if not self.cap.isOpened():
            self.finished.emit()
            return

        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        while self.is_playing:
            if self.is_paused:
                self.msleep(int(100))
                continue

            ret, frame = self.cap.read()
            if not ret:
                self.current_frame = 0
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue

            self.current_frame = int(self.cap.get(cv2.CAP_PROP_POS_FRAMES))
            self.frame_ready.emit(frame)
            
            delay = int(1000 / self.fps)
            self.msleep(delay)

        if self.cap:
            self.cap.release()
        self.finished.emit()

    def play(self):
        self.is_playing = True
        self.is_paused = False
        if not self.isRunning():
            self.start()

    def pause(self):
        self.is_paused = True

    def resume(self):
        self.is_paused = False

    def stop(self):
        self.is_playing = False
        self.is_paused = False
        self.wait()

    def seek(self, frame_number):
        if self.cap:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            self.current_frame = frame_number
            if self.is_paused or not self.is_playing:
                ret, frame = self.cap.read()
                if ret:
                    self.frame_ready.emit(frame)


class VideoEditor(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("视频编辑器")
        self.setGeometry(100, 100, 1200, 800)
        self.setMinimumSize(1000, 700)

        self.video_info = VideoInfo()
        self.video_clip = None
        self.player_thread = None
        self.is_playing = False
        self.is_paused = False
        self.current_time = 0.0

        self.media_player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.media_player.setAudioOutput(self.audio_output)
        self.audio_output.setVolume(50)

        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(10, 10, 10, 10)

        top_toolbar = QHBoxLayout()
        
        self.import_btn = QPushButton("导入视频")
        self.import_btn.setMinimumHeight(40)
        self.import_btn.clicked.connect(self.import_video)
        top_toolbar.addWidget(self.import_btn)

        top_toolbar.addStretch()
        main_layout.addLayout(top_toolbar)

        content_layout = QHBoxLayout()

        left_layout = QVBoxLayout()
        
        self.preview_label = QLabel()
        self.preview_label.setMinimumSize(640, 480)
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setStyleSheet("""
            QLabel {
                background-color: #1a1a2e;
                border: 2px solid #16213e;
                border-radius: 8px;
            }
        """)
        self.preview_label.setText("请导入视频文件")
        self.preview_label.setFont(QFont("Arial", 14))
        self.preview_label.setStyleSheet("""
            QLabel {
                background-color: #1a1a2e;
                border: 2px solid #16213e;
                border-radius: 8px;
                color: #e94560;
            }
        """)
        left_layout.addWidget(self.preview_label)

        control_layout = QVBoxLayout()

        progress_layout = QHBoxLayout()
        
        self.time_label = QLabel("00:00:00 / 00:00:00")
        self.time_label.setFont(QFont("Arial", 10))
        progress_layout.addWidget(self.time_label)

        self.progress_slider = QSlider(Qt.Orientation.Horizontal)
        self.progress_slider.setMinimum(0)
        self.progress_slider.setMaximum(1000)
        self.progress_slider.setValue(0)
        self.progress_slider.setEnabled(False)
        self.progress_slider.sliderPressed.connect(self.on_slider_pressed)
        self.progress_slider.sliderReleased.connect(self.on_slider_released)
        progress_layout.addWidget(self.progress_slider, 1)

        control_layout.addLayout(progress_layout)

        play_control_layout = QHBoxLayout()
        play_control_layout.addStretch()

        self.play_btn = QPushButton("播放")
        self.play_btn.setMinimumSize(80, 35)
        self.play_btn.clicked.connect(self.toggle_play_pause)
        self.play_btn.setEnabled(False)
        play_control_layout.addWidget(self.play_btn)

        self.stop_btn = QPushButton("停止")
        self.stop_btn.setMinimumSize(80, 35)
        self.stop_btn.clicked.connect(self.stop_video)
        self.stop_btn.setEnabled(False)
        play_control_layout.addWidget(self.stop_btn)

        play_control_layout.addStretch()
        control_layout.addLayout(play_control_layout)

        left_layout.addLayout(control_layout)
        content_layout.addLayout(left_layout, 2)

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_panel.setMaximumWidth(350)

        info_group = QGroupBox("视频信息")
        info_layout = QGridLayout()
        
        info_labels = [
            ("文件名:", "file_name"),
            ("分辨率:", "resolution"),
            ("帧率:", "fps"),
            ("时长:", "duration"),
            ("编码:", "codec"),
            ("码率:", "bitrate"),
            ("声道:", "channels"),
            ("采样率:", "sample_rate")
        ]

        self.info_widgets = {}
        for i, (label_text, key) in enumerate(info_labels):
            label = QLabel(label_text)
            label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
            value_label = QLabel("-")
            value_label.setFont(QFont("Arial", 10))
            value_label.setWordWrap(True)
            self.info_widgets[key] = value_label
            
            info_layout.addWidget(label, i, 0)
            info_layout.addWidget(value_label, i, 1)

        info_group.setLayout(info_layout)
        right_layout.addWidget(info_group)

        export_group = QGroupBox("帧导出设置")
        export_layout = QVBoxLayout()

        hint_label = QLabel("提示: 拖动进度条或直接输入时间点，然后点击导出")
        hint_label.setStyleSheet("color: #666; font-size: 11px;")
        export_layout.addWidget(hint_label)

        time_layout = QHBoxLayout()
        time_label = QLabel("导出时间点 (秒):")
        self.export_time_spin = QDoubleSpinBox()
        self.export_time_spin.setMinimum(0)
        self.export_time_spin.setMaximum(99999)
        self.export_time_spin.setDecimals(3)
        self.export_time_spin.setValue(0)
        self.export_time_spin.setEnabled(False)
        time_layout.addWidget(time_label)
        time_layout.addWidget(self.export_time_spin)
        export_layout.addLayout(time_layout)

        format_layout = QHBoxLayout()
        format_label = QLabel("导出格式:")
        self.format_label = QLabel("PNG/JPG (导出时选择)")
        format_layout.addWidget(format_label)
        format_layout.addWidget(self.format_label)
        format_layout.addStretch()
        export_layout.addLayout(format_layout)

        export_btn_layout = QHBoxLayout()
        self.export_frame_btn = QPushButton("导出当前帧")
        self.export_frame_btn.setMinimumHeight(35)
        self.export_frame_btn.clicked.connect(self.export_current_frame)
        self.export_frame_btn.setEnabled(False)
        export_btn_layout.addWidget(self.export_frame_btn)
        export_layout.addLayout(export_btn_layout)

        export_group.setLayout(export_layout)
        right_layout.addWidget(export_group)

        right_layout.addStretch()
        content_layout.addWidget(right_panel, 1)

        main_layout.addLayout(content_layout)

    def import_video(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择视频文件",
            "",
            "视频文件 (*.mp4 *.avi *.mov *.mkv *.flv *.wmv *.webm *.m4v);;所有文件 (*.*)"
        )

        if not file_path:
            return

        try:
            if not os.path.exists(file_path):
                self.show_error_message("文件不存在", "选择的文件不存在，请检查路径是否正确。")
                return

            file_ext = os.path.splitext(file_path)[1].lower()
            valid_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.webm', '.m4v']
            
            if file_ext not in valid_extensions:
                self.show_error_message("无效文件类型", "选择的文件不是有效的视频文件格式。\n支持的格式: MP4, AVI, MOV, MKV, FLV, WMV, WebM, M4V")
                return

            if self.player_thread:
                self.player_thread.stop()
                self.player_thread = None

            if self.video_clip:
                self.video_clip.close()
                self.video_clip = None

            self.video_info = VideoInfo()
            self.video_info.file_path = file_path
            self.video_info.file_name = os.path.basename(file_path)

            cap = cv2.VideoCapture(file_path)
            if not cap.isOpened():
                self.show_error_message("无法打开视频", "无法打开视频文件，文件可能已损坏或格式不支持。")
                return

            self.video_info.width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.video_info.height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            self.video_info.fps = cap.get(cv2.CAP_PROP_FPS)
            self.video_info.duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / self.video_info.fps if self.video_info.fps > 0 else 0
            
            fourcc = int(cap.get(cv2.CAP_PROP_FOURCC))
            self.video_info.codec = "".join([chr((fourcc >> 8 * i) & 0xFF) for i in range(4)])
            
            self.video_info.bitrate = int(cap.get(cv2.CAP_PROP_BITRATE))
            
            ret, frame = cap.read()
            if ret:
                self.display_frame(frame)
            
            cap.release()

            try:
                self.video_clip = VideoFileClip(file_path)
                if self.video_clip.audio:
                    self.video_info.channels = self.video_clip.audio.nchannels
                    self.video_info.sample_rate = self.video_clip.audio.fps
                else:
                    self.video_info.channels = 0
                    self.video_info.sample_rate = 0
            except Exception as e:
                print(f"MoviePy 加载音频信息失败: {e}")
                self.video_info.channels = 0
                self.video_info.sample_rate = 0

            self.update_video_info()

            self.progress_slider.setEnabled(True)
            self.progress_slider.setMaximum(int(self.video_info.duration * 1000))
            self.export_time_spin.setMaximum(self.video_info.duration)
            self.export_time_spin.setEnabled(True)
            self.play_btn.setEnabled(True)
            self.stop_btn.setEnabled(True)
            self.export_frame_btn.setEnabled(True)

            self.media_player.setSource(QUrl.fromLocalFile(file_path))

            self.current_time = 0.0
            self.is_playing = False
            self.is_paused = False
            self.play_btn.setText("播放")
            self.update_time_label()

        except cv2.error as e:
            self.show_error_message("OpenCV 错误", f"处理视频时发生OpenCV错误:\n{str(e)}")
        except Exception as e:
            self.show_error_message("导入失败", f"导入视频时发生错误:\n{str(e)}\n\n文件可能已损坏或格式不支持。")

    def update_video_info(self):
        self.info_widgets["file_name"].setText(self.video_info.file_name)
        self.info_widgets["resolution"].setText(f"{self.video_info.width} x {self.video_info.height}")
        self.info_widgets["fps"].setText(f"{self.video_info.fps:.2f} fps")
        
        duration_str = self.format_time(self.video_info.duration)
        self.info_widgets["duration"].setText(duration_str)
        
        self.info_widgets["codec"].setText(self.video_info.codec)
        
        bitrate_str = f"{self.video_info.bitrate / 1000:.2f} kbps" if self.video_info.bitrate > 0 else "未知"
        self.info_widgets["bitrate"].setText(bitrate_str)
        
        channels_str = f"{self.video_info.channels} 声道" if self.video_info.channels > 0 else "无音频"
        self.info_widgets["channels"].setText(channels_str)
        
        sample_rate_str = f"{self.video_info.sample_rate} Hz" if self.video_info.sample_rate > 0 else "无音频"
        self.info_widgets["sample_rate"].setText(sample_rate_str)

    def format_time(self, seconds):
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    def update_time_label(self):
        current_str = self.format_time(self.current_time)
        total_str = self.format_time(self.video_info.duration) if self.video_info.duration > 0 else "00:00:00"
        self.time_label.setText(f"{current_str} / {total_str}")

    def display_frame(self, frame):
        if frame is None:
            return

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        label_width = self.preview_label.width()
        label_height = self.preview_label.height()
        
        frame_height, frame_width = rgb_frame.shape[:2]
        scale = min(label_width / frame_width, label_height / frame_height)
        new_width = int(frame_width * scale)
        new_height = int(frame_height * scale)
        
        resized_frame = cv2.resize(rgb_frame, (new_width, new_height))
        
        h, w, ch = resized_frame.shape
        bytes_per_line = ch * w
        q_image = QImage(resized_frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(q_image)
        
        self.preview_label.setPixmap(pixmap)

    def toggle_play_pause(self):
        if not self.video_info.file_path:
            return

        if self.is_playing:
            if self.is_paused:
                self.resume_video()
            else:
                self.pause_video()
        else:
            self.play_video()

    def play_video(self):
        if not self.video_info.file_path:
            return

        if self.player_thread is None:
            self.player_thread = VideoPlayerThread(self.video_info.file_path)
            self.player_thread.frame_ready.connect(self.on_frame_ready)
            self.player_thread.finished.connect(self.on_player_finished)

        self.is_playing = True
        self.is_paused = False
        self.play_btn.setText("暂停")
        
        if self.current_time > 0:
            frame_number = int(self.current_time * self.video_info.fps)
            self.player_thread.seek(frame_number)
            self.media_player.setPosition(int(self.current_time * 1000))
        
        self.player_thread.play()
        self.media_player.play()

    def pause_video(self):
        if self.player_thread:
            self.player_thread.pause()
        self.media_player.pause()
        self.is_paused = True
        self.play_btn.setText("继续")

    def resume_video(self):
        if self.player_thread:
            self.player_thread.resume()
        self.media_player.play()
        self.is_paused = False
        self.play_btn.setText("暂停")

    def stop_video(self):
        if self.player_thread:
            self.player_thread.stop()
            self.player_thread = None
        
        self.media_player.stop()
        
        self.is_playing = False
        self.is_paused = False
        self.current_time = 0.0
        self.play_btn.setText("播放")
        self.progress_slider.setValue(0)
        self.update_time_label()

        if self.video_clip and self.video_clip.duration > 0:
            try:
                frame = self.video_clip.get_frame(0)
                frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                self.display_frame(frame)
            except Exception as e:
                print(f"获取首帧失败: {e}")

    def on_frame_ready(self, frame):
        self.display_frame(frame)
        
        if self.player_thread:
            self.current_time = self.player_thread.current_frame / self.player_thread.fps
            self.progress_slider.setValue(int(self.current_time * 1000))
            self.update_time_label()

    def on_player_finished(self):
        self.media_player.stop()
        self.is_playing = False
        self.is_paused = False
        self.current_time = 0.0
        self.play_btn.setText("播放")
        self.progress_slider.setValue(0)
        self.update_time_label()

    def on_slider_pressed(self):
        if self.player_thread and self.is_playing:
            self.player_thread.pause()
            self.media_player.pause()

    def on_slider_released(self):
        value = self.progress_slider.value()
        self.current_time = value / 1000.0
        self.export_time_spin.setValue(self.current_time)
        self.update_time_label()

        self.media_player.setPosition(int(self.current_time * 1000))

        if self.player_thread:
            frame_number = int(self.current_time * self.video_info.fps)
            self.player_thread.seek(frame_number)
            
            if self.is_playing and not self.is_paused:
                self.player_thread.resume()
                self.media_player.play()
        else:
            if self.video_clip:
                try:
                    frame = self.video_clip.get_frame(self.current_time)
                    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                    self.display_frame(frame)
                except Exception as e:
                    print(f"获取帧失败: {e}")

    def export_current_frame(self):
        if not self.video_info.file_path or not self.video_clip:
            self.show_error_message("无法导出", "没有可导出的视频帧。")
            return

        export_time = self.export_time_spin.value()
        
        if export_time < 0 or export_time > self.video_info.duration:
            self.show_error_message("无效时间", "导出时间点超出视频时长范围。")
            return

        try:
            project_dir = os.path.dirname(os.path.abspath(__file__))
            exports_dir = os.path.join(project_dir, "exports")
            
            if not os.path.exists(exports_dir):
                os.makedirs(exports_dir)
            
            default_filename = f"frame_{self.format_time(export_time).replace(':', '_')}.png"
            default_path = os.path.join(exports_dir, default_filename)

            file_path, selected_filter = QFileDialog.getSaveFileName(
                self,
                "保存帧图片",
                default_path,
                "PNG图片 (*.png);;JPEG图片 (*.jpg *.jpeg)"
            )

            if not file_path:
                return

            if not file_path.lower().endswith(('.png', '.jpg', '.jpeg')):
                if 'PNG' in selected_filter:
                    file_path += '.png'
                else:
                    file_path += '.jpg'

            target_dir = os.path.dirname(file_path)
            if target_dir and not os.path.exists(target_dir):
                os.makedirs(target_dir)

            frame = self.video_clip.get_frame(export_time)
            
            pil_image = Image.fromarray(frame)
            
            if file_path.lower().endswith('.png'):
                pil_image.save(file_path, 'PNG')
            else:
                pil_image.save(file_path, 'JPEG', quality=95)

            QMessageBox.information(
                self,
                "导出成功",
                f"帧图片已成功导出到:\n{file_path}\n\n提示: 如果需要保存到桌面，请在文件对话框中导航到桌面。"
            )

        except PermissionError as e:
            project_dir = os.path.dirname(os.path.abspath(__file__))
            exports_dir = os.path.join(project_dir, "exports")
            
            reply = QMessageBox.question(
                self,
                "权限不足",
                f"无法保存到所选位置，可能是沙箱环境限制。\n\n"
                f"错误信息: {str(e)}\n\n"
                f"是否自动保存到项目目录？\n"
                f"位置: {exports_dir}",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                try:
                    if not os.path.exists(exports_dir):
                        os.makedirs(exports_dir)
                    
                    default_filename = f"frame_{self.format_time(export_time).replace(':', '_')}.png"
                    file_path = os.path.join(exports_dir, default_filename)
                    
                    frame = self.video_clip.get_frame(export_time)
                    pil_image = Image.fromarray(frame)
                    pil_image.save(file_path, 'PNG')
                    
                    QMessageBox.information(
                        self,
                        "导出成功",
                        f"由于权限限制，帧图片已保存到项目目录:\n{file_path}"
                    )
                except Exception as e2:
                    self.show_error_message("导出失败", f"即使保存到项目目录也失败:\n{str(e2)}")
            else:
                self.show_error_message(
                    "权限不足", 
                    f"无法保存到该位置。\n\n"
                    f"建议: 尝试保存到以下位置之一:\n"
                    f"1. 项目目录: {project_dir}\n"
                    f"2. 使用文件对话框中的 'exports' 文件夹\n\n"
                    f"错误信息: {str(e)}"
                )
        except Exception as e:
            self.show_error_message("导出失败", f"导出帧图片时发生错误:\n{str(e)}")

    def show_error_message(self, title, message):
        QMessageBox.critical(self, title, message)

    def closeEvent(self, event):
        if self.player_thread:
            self.player_thread.stop()
        
        self.media_player.stop()
        
        if self.video_clip:
            self.video_clip.close()
        
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    window = VideoEditor()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
