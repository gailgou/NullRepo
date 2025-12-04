import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import vlc
import os
from pathlib import Path
import time
from config import Config

class VideoPlayer:
    def __init__(self, root):
        self.root = root
        self.config = Config()
        
        self.root.title(self.config.WINDOW_TITLE)
        self.root.geometry(f"{self.config.WINDOW_WIDTH}x{self.config.WINDOW_HEIGHT}")
        self.root.configure(bg=self.config.COLORS["background"])
        
        # 初始化VLC播放器
        self.instance = vlc.Instance()
        self.player = self.instance.media_player_new()
        
        # 播放列表
        self.playlist = []
        self.current_index = -1
        
        # 定时器
        self.update_timer = None
        
        self.setup_ui()
        self.style_ui()
        
    def setup_ui(self):
        # 主容器
        main_frame = tk.Frame(self.root, bg=self.config.COLORS["background"])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 视频播放区域
        self.video_frame = tk.Frame(main_frame, bg=self.config.COLORS["video_background"], relief=tk.SUNKEN)
        self.video_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # 播放列表区域
        playlist_frame = tk.Frame(main_frame, bg=self.config.COLORS["playlist_background"], relief=tk.SUNKEN)
        playlist_frame.pack(side=tk.RIGHT, fill=tk.BOTH, width=self.config.PLAYLIST_WIDTH)
        
        # 播放列表标题
        playlist_title = tk.Label(
            playlist_frame, 
            text="播放列表", 
            bg=self.config.COLORS["playlist_background"], 
            fg=self.config.COLORS["text"], 
            font=self.config.FONTS["title"]
        )
        playlist_title.pack(pady=10)
        
        # 播放列表树
        self.playlist_tree = ttk.Treeview(
            playlist_frame, 
            columns=self.config.PLAYLIST_COLUMNS, 
            show="headings", 
            height=20
        )
        
        for col in self.config.PLAYLIST_COLUMNS:
            self.playlist_tree.heading(col, text=col)
            width = self.config.PLAYLIST_COLUMN_WIDTHS.get(col, 100)
            self.playlist_tree.column(col, width=width, anchor=tk.CENTER)
            
        self.playlist_tree.column("文件名", anchor=tk.W)
        self.playlist_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.playlist_tree.bind("<<TreeviewSelect>>", self.on_playlist_select)
        
        # 导入按钮
        import_btn = tk.Button(
            playlist_frame, 
            text=self.config.BUTTON_TEXT["import"], 
            command=self.import_videos, 
            bg=self.config.COLORS["button_background"], 
            fg=self.config.COLORS["text"], 
            relief=tk.FLAT,
            font=self.config.FONTS["button"]
        )
        import_btn.pack(pady=10, padx=10, fill=tk.X)
        
        # 控制区域
        control_frame = tk.Frame(self.root, bg=self.config.COLORS["background"])
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 播放控制按钮
        self.prev_btn = tk.Button(
            control_frame, 
            text=self.config.BUTTON_TEXT["previous"], 
            command=self.play_previous, 
            bg=self.config.COLORS["button_background"], 
            fg=self.config.COLORS["text"], 
            relief=tk.FLAT, 
            width=10,
            font=self.config.FONTS["button"]
        )
        self.prev_btn.pack(side=tk.LEFT, padx=5)
        
        self.play_pause_btn = tk.Button(
            control_frame, 
            text=self.config.BUTTON_TEXT["play"], 
            command=self.toggle_play_pause, 
            bg=self.config.COLORS["button_background"], 
            fg=self.config.COLORS["text"], 
            relief=tk.FLAT, 
            width=10,
            font=self.config.FONTS["button"]
        )
        self.play_pause_btn.pack(side=tk.LEFT, padx=5)
        
        self.next_btn = tk.Button(
            control_frame, 
            text=self.config.BUTTON_TEXT["next"], 
            command=self.play_next, 
            bg=self.config.COLORS["button_background"], 
            fg=self.config.COLORS["text"], 
            relief=tk.FLAT, 
            width=10,
            font=self.config.FONTS["button"]
        )
        self.next_btn.pack(side=tk.LEFT, padx=5)
        
        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Scale(
            control_frame, 
            variable=self.progress_var, 
            from_=0, 
            to=100, 
            orient=tk.HORIZONTAL, 
            command=self.seek
        )
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        
        # 时间显示
        self.time_label = tk.Label(
            control_frame, 
            text="00:00 / 00:00", 
            bg=self.config.COLORS["background"], 
            fg=self.config.COLORS["text"], 
            font=self.config.FONTS["text"]
        )
        self.time_label.pack(side=tk.RIGHT, padx=5)
        
        # 音量控制
        self.volume_var = tk.DoubleVar(value=self.config.DEFAULT_VOLUME)
        self.volume_scale = ttk.Scale(
            control_frame, 
            variable=self.volume_var, 
            from_=0, 
            to=100, 
            orient=tk.HORIZONTAL, 
            command=self.set_volume
        )
        self.volume_scale.pack(side=tk.RIGHT, width=100, padx=5)
        
        self.volume_label = tk.Label(
            control_frame, 
            text=self.config.BUTTON_TEXT["volume"], 
            bg=self.config.COLORS["background"], 
            fg=self.config.COLORS["text"], 
            font=self.config.FONTS["text"]
        )
        self.volume_label.pack(side=tk.RIGHT, padx=5)
        
        # 绑定VLC播放器到视频帧
        self.player.set_hwnd(self.video_frame.winfo_id())
        
    def style_ui(self):
        # 设置ttk样式
        style = ttk.Style()
        style.theme_use("clam")
        
        # 进度条样式
        style.configure("Horizontal.TScale", 
                       background=self.config.COLORS["background"],
                       troughcolor=self.config.COLORS["progress_trough"],
                       slidercolor=self.config.COLORS["progress_slider"],
                       bordercolor=self.config.COLORS["border"])
        
        # 播放列表样式
        style.configure("Treeview",
                       background=self.config.COLORS["playlist_background"],
                       foreground=self.config.COLORS["text"],
                       fieldbackground=self.config.COLORS["playlist_background"],
                       bordercolor=self.config.COLORS["border"],
                       relief=tk.FLAT)
        
        style.configure("Treeview.Heading",
                       background=self.config.COLORS["button_background"],
                       foreground=self.config.COLORS["text"],
                       relief=tk.FLAT)
        
        style.map("Treeview",
                  background=[("selected", self.config.COLORS["selected_item"])],
                  foreground=[("selected", self.config.COLORS["text"])])
        
    def import_videos(self):
        file_paths = filedialog.askopenfilenames(
            title="选择视频文件",
            filetypes=self.config.SUPPORTED_FORMATS
        )
        
        if file_paths:
            for file_path in file_paths:
                if file_path not in self.playlist:
                    self.playlist.append(file_path)
                    file_info = self.get_file_info(file_path)
                    self.playlist_tree.insert("", tk.END, values=file_info)
            
            if self.current_index == -1 and self.playlist:
                self.current_index = 0
                self.load_video(self.playlist[self.current_index])
        
    def get_file_info(self, file_path):
        file_name = Path(file_path).name
        file_size = os.path.getsize(file_path)
        file_size_str = self.config.SIZE_FORMAT.format(file_size / (1024 * 1024))
        
        # 尝试获取视频时长
        try:
            media = self.instance.media_new(file_path)
            media.parse()
            duration = media.get_duration() / 1000  # 转换为秒
            duration_str = time.strftime(self.config.TIME_FORMAT, time.gmtime(duration))
        except:
            duration_str = "--:--"
        
        return (file_name, duration_str, file_size_str)
        
    def load_video(self, file_path):
        media = self.instance.media_new(file_path)
        self.player.set_media(media)
        self.player.play()
        self.play_pause_btn.config(text=self.config.BUTTON_TEXT["pause"])
        self.update_progress()
        
    def toggle_play_pause(self):
        if not self.playlist:
            messagebox.showinfo("提示", self.config.MESSAGES["no_videos"])
            return
            
        if self.player.is_playing():
            self.player.pause()
            self.play_pause_btn.config(text=self.config.BUTTON_TEXT["play"])
            if self.update_timer:
                self.root.after_cancel(self.update_timer)
        else:
            if self.current_index == -1:
                self.current_index = 0
                self.load_video(self.playlist[self.current_index])
            else:
                self.player.play()
                self.play_pause_btn.config(text=self.config.BUTTON_TEXT["pause"])
                self.update_progress()
        
    def play_previous(self):
        if not self.playlist:
            return
            
        if self.current_index > 0:
            self.current_index -= 1
            self.load_video(self.playlist[self.current_index])
            self.select_playlist_item()
        else:
            messagebox.showinfo("提示", self.config.MESSAGES["first_video"])
        
    def play_next(self):
        if not self.playlist:
            return
            
        if self.current_index < len(self.playlist) - 1:
            self.current_index += 1
            self.load_video(self.playlist[self.current_index])
            self.select_playlist_item()
        else:
            messagebox.showinfo("提示", self.config.MESSAGES["last_video"])
        
    def on_playlist_select(self, event):
        selection = self.playlist_tree.selection()
        if selection:
            item = self.playlist_tree.item(selection[0])
            file_name = item["values"][0]
            for i, path in enumerate(self.playlist):
                if Path(path).name == file_name:
                    self.current_index = i
                    self.load_video(path)
                    break
        
    def select_playlist_item(self):
        for item in self.playlist_tree.get_children():
            self.playlist_tree.selection_remove(item)
        
        if self.current_index >= 0 and self.current_index < len(self.playlist):
            self.playlist_tree.selection_add(self.playlist_tree.get_children()[self.current_index])
            self.playlist_tree.see(self.playlist_tree.get_children()[self.current_index])
        
    def update_progress(self):
        if self.player.is_playing():
            duration = self.player.get_length() / 1000  # 总时长（秒）
            current_time = self.player.get_time() / 1000  # 当前时间（秒）
            
            if duration > 0:
                progress = (current_time / duration) * 100
                self.progress_var.set(progress)
                
                # 更新时间显示
                current_str = time.strftime(self.config.TIME_FORMAT, time.gmtime(current_time))
                duration_str = time.strftime(self.config.TIME_FORMAT, time.gmtime(duration))
                self.time_label.config(text=f"{current_str} / {duration_str}")
                
            # 检查是否播放完毕
            if self.config.AUTO_PLAY_NEXT and current_time >= duration - 0.5:
                self.play_next()
                return
            
        self.update_timer = self.root.after(self.config.UPDATE_INTERVAL, self.update_progress)
        
    def seek(self, value):
        if self.player.is_playing() or self.player.get_time() > 0:
            duration = self.player.get_length() / 1000
            seek_time = (float(value) / 100) * duration
            self.player.set_time(int(seek_time * 1000))
        
    def set_volume(self, value):
        volume = int(float(value))
        self.player.audio_set_volume(volume)
        
    def on_closing(self):
        if self.update_timer:
            self.root.after_cancel(self.update_timer)
        
        if self.player.is_playing():
            self.player.stop()
        
        self.root.destroy()
        
if __name__ == "__main__":
    root = tk.Tk()
    player = VideoPlayer(root)
    root.protocol("WM_DELETE_WINDOW", player.on_closing)
    root.mainloop()