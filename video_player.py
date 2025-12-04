import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import vlc
import os
from pathlib import Path
import time

class VideoPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("视频播放器")
        self.root.geometry("1200x800")
        self.root.configure(bg="#1a1a1a")
        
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
        main_frame = tk.Frame(self.root, bg="#1a1a1a")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 视频播放区域
        self.video_frame = tk.Frame(main_frame, bg="#000000", relief=tk.SUNKEN)
        self.video_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # 播放列表区域
        playlist_frame = tk.Frame(main_frame, bg="#2a2a2a", relief=tk.SUNKEN, width=300)
        playlist_frame.pack(side=tk.RIGHT, fill=tk.BOTH)
        
        # 播放列表标题
        playlist_title = tk.Label(playlist_frame, text="播放列表", bg="#2a2a2a", fg="#ffffff", font=("Arial", 12, "bold"))
        playlist_title.pack(pady=10)
        
        # 播放列表树
        columns = ("文件名", "时长", "大小")
        self.playlist_tree = ttk.Treeview(playlist_frame, columns=columns, show="headings", height=20)
        
        for col in columns:
            self.playlist_tree.heading(col, text=col)
            self.playlist_tree.column(col, width=100, anchor=tk.CENTER)
            
        self.playlist_tree.column("文件名", width=150, anchor=tk.W)
        self.playlist_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.playlist_tree.bind("<<TreeviewSelect>>", self.on_playlist_select)
        
        # 导入按钮
        import_btn = tk.Button(playlist_frame, text="导入视频", command=self.import_videos, bg="#4a4a4a", fg="#ffffff", relief=tk.FLAT, font=("Arial", 10))
        import_btn.pack(pady=10, padx=10, fill=tk.X)
        
        # 控制区域
        control_frame = tk.Frame(self.root, bg="#1a1a1a")
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 播放控制按钮
        self.prev_btn = tk.Button(control_frame, text="上一个", command=self.play_previous, bg="#4a4a4a", fg="#ffffff", relief=tk.FLAT, width=10, font=("Arial", 10))
        self.prev_btn.pack(side=tk.LEFT, padx=5)
        
        self.play_pause_btn = tk.Button(control_frame, text="播放", command=self.toggle_play_pause, bg="#4a4a4a", fg="#ffffff", relief=tk.FLAT, width=10, font=("Arial", 10))
        self.play_pause_btn.pack(side=tk.LEFT, padx=5)
        
        self.next_btn = tk.Button(control_frame, text="下一个", command=self.play_next, bg="#4a4a4a", fg="#ffffff", relief=tk.FLAT, width=10, font=("Arial", 10))
        self.next_btn.pack(side=tk.LEFT, padx=5)
        
        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Scale(control_frame, variable=self.progress_var, from_=0, to=100, orient=tk.HORIZONTAL, command=self.seek)
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        
        # 时间显示
        self.time_label = tk.Label(control_frame, text="00:00 / 00:00", bg="#1a1a1a", fg="#ffffff", font=("Arial", 10))
        self.time_label.pack(side=tk.RIGHT, padx=5)
        
        # 音量控制
        self.volume_var = tk.DoubleVar(value=70)
        self.volume_scale = ttk.Scale(control_frame, variable=self.volume_var, from_=0, to=100, orient=tk.HORIZONTAL, command=self.set_volume)
        self.volume_scale.pack(side=tk.RIGHT, padx=5)
        
        self.volume_label = tk.Label(control_frame, text="音量", bg="#1a1a1a", fg="#ffffff", font=("Arial", 10))
        self.volume_label.pack(side=tk.RIGHT, padx=5)
        
        # 绑定VLC播放器到视频帧（根据操作系统选择不同方法）
        try:
            # macOS使用set_nsobject
            self.player.set_nsobject(self.video_frame.winfo_id())
        except AttributeError:
            # Windows使用set_hwnd
            self.player.set_hwnd(self.video_frame.winfo_id())
        
    def style_ui(self):
        # 设置ttk样式
        style = ttk.Style()
        style.theme_use("clam")
        
        # 进度条样式
        style.configure("Horizontal.TScale", 
                       background="#1a1a1a",
                       troughcolor="#4a4a4a",
                       slidercolor="#007acc",
                       bordercolor="#4a4a4a")
        
        # 播放列表样式
        style.configure("Treeview",
                       background="#2a2a2a",
                       foreground="#ffffff",
                       fieldbackground="#2a2a2a",
                       bordercolor="#4a4a4a",
                       relief=tk.FLAT)
        
        style.configure("Treeview.Heading",
                       background="#4a4a4a",
                       foreground="#ffffff",
                       relief=tk.FLAT)
        
        style.map("Treeview",
                  background=[("selected", "#007acc")],
                  foreground=[("selected", "#ffffff")])
        
    def import_videos(self):
        file_paths = filedialog.askopenfilenames(
            title="选择视频文件",
            filetypes=[
                ("视频文件", "*.mp4 *.mov *.avi *.mkv *.flv *.wmv *.webm"),
                ("所有文件", "*.*")
            ]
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
        file_size_mb = f"{file_size / (1024 * 1024):.2f} MB"
        
        # 尝试获取视频时长
        try:
            media = self.instance.media_new(file_path)
            media.parse()
            duration = media.get_duration() / 1000  # 转换为秒
            duration_str = time.strftime("%M:%S", time.gmtime(duration))
        except:
            duration_str = "--:--"
        
        return (file_name, duration_str, file_size_mb)
        
    def load_video(self, file_path):
        media = self.instance.media_new(file_path)
        self.player.set_media(media)
        self.player.play()
        self.play_pause_btn.config(text="暂停")
        self.update_progress()
        
    def toggle_play_pause(self):
        if not self.playlist:
            messagebox.showinfo("提示", "请先导入视频文件")
            return
            
        if self.player.is_playing():
            self.player.pause()
            self.play_pause_btn.config(text="播放")
            if self.update_timer:
                self.root.after_cancel(self.update_timer)
        else:
            if self.current_index == -1:
                self.current_index = 0
                self.load_video(self.playlist[self.current_index])
            else:
                self.player.play()
                self.play_pause_btn.config(text="暂停")
                self.update_progress()
        
    def play_previous(self):
        if not self.playlist:
            return
            
        if self.current_index > 0:
            self.current_index -= 1
            self.load_video(self.playlist[self.current_index])
            self.select_playlist_item()
        else:
            messagebox.showinfo("提示", "已经是第一个视频")
        
    def play_next(self):
        if not self.playlist:
            return
            
        if self.current_index < len(self.playlist) - 1:
            self.current_index += 1
            self.load_video(self.playlist[self.current_index])
            self.select_playlist_item()
        else:
            messagebox.showinfo("提示", "已经是最后一个视频")
        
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
                current_str = time.strftime("%M:%S", time.gmtime(current_time))
                duration_str = time.strftime("%M:%S", time.gmtime(duration))
                self.time_label.config(text=f"{current_str} / {duration_str}")
                
            # 检查是否播放完毕
            if current_time >= duration - 0.5:
                self.play_next()
                return
            
        self.update_timer = self.root.after(100, self.update_progress)
        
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