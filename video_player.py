import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import cv2
from PIL import Image, ImageTk
import os
import time

class VideoPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("桌面视频播放器")
        self.root.geometry("1280x720")
        self.root.configure(bg="#1a1a1a")
        
        # 固定窗口大小
        self.root.resizable(False, False)

        # 视频播放相关变量
        self.cap = None
        self.current_frame = None
        self.is_playing = False
        self.current_video_index = 0
        self.playlist = []
        self.total_frames = 0
        self.current_frame_num = 0
        self.video_fps = 0
        
        # 视频原始尺寸
        self.video_width = 0
        self.video_height = 0

        # 创建UI组件
        self.create_widgets()
        
    def create_widgets(self):
        # 主容器
        main_container = tk.Frame(self.root, bg="#1a1a1a")
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 视频显示区域
        self.video_frame = tk.Frame(main_container, bg="#000000")
        self.video_frame.grid(row=0, column=0, sticky=tk.NSEW)
        
        self.video_label = tk.Label(self.video_frame, bg="#000000")
        self.video_label.pack(fill=tk.BOTH, expand=True)
        
        # 播放列表区域
        playlist_container = tk.Frame(main_container, bg="#2a2a2a")
        playlist_container.grid(row=0, column=1, sticky=tk.NSEW, padx=(10, 0))
        
        # 播放列表标题
        playlist_title = tk.Label(playlist_container, text="播放列表", 
                                    bg="#2a2a2a", fg="#ffffff", font=('Arial', 12, 'bold'))
        playlist_title.pack(pady=10, padx=10)
        
        # 播放列表框
        self.playlist_box = tk.Listbox(playlist_container, bg="#3a3a3a", fg="#ffffff", 
                                          selectbackground="#4a4a4a", selectforeground="#ffffff",
                                          relief=tk.FLAT, font=('Arial', 10))
        self.playlist_box.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        self.playlist_box.bind('<Double-Button-1>', self.play_selected)
        
        # 控制栏
        control_container = tk.Frame(self.root, bg="#2a2a2a", height=70)
        control_container.pack(fill=tk.X, padx=10, pady=(0, 10))
        control_container.pack_propagate(False)
        
        # 按钮样式配置
        button_style = {'bg': '#3a3a3a', 'fg': '#ffffff', 'relief': tk.FLAT, 
                         'padx': 15, 'pady': 8, 'font': ('Arial', 10, 'bold')}
        
        # 导入按钮
        self.import_btn = tk.Button(control_container, text="导入视频", 
                                      command=self.import_video, **button_style)
        self.import_btn.pack(side=tk.LEFT, padx=10, pady=15)
        
        # 分割线
        tk.Frame(control_container, width=2, bg="#4a4a4a").pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # 上一个按钮
        self.prev_btn = tk.Button(control_container, text="上一个", 
                                    command=self.previous_video, **button_style)
        self.prev_btn.pack(side=tk.LEFT, padx=5, pady=15)
        
        # 下一个按钮
        self.next_btn = tk.Button(control_container, text="下一个", 
                                    command=self.next_video, **button_style)
        self.next_btn.pack(side=tk.LEFT, padx=5, pady=15)
        
        # 分割线
        tk.Frame(control_container, width=2, bg="#4a4a4a").pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # 播放暂停按钮
        self.play_pause_btn = tk.Button(control_container, text="播放", 
                                           command=self.play_pause, **button_style)
        self.play_pause_btn.pack(side=tk.LEFT, padx=5, pady=15)
        
        # 进度条
        progress_container = tk.Frame(control_container, bg="#2a2a2a")
        progress_container.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10, pady=15)
        
        self.progress_bar = ttk.Scale(progress_container, from_=0, to=100, orient=tk.HORIZONTAL,
                                        command=self.seek, length=500)
        self.progress_bar.pack(fill=tk.X, expand=True)
        
        # 配置网格权重
        main_container.grid_columnconfigure(0, weight=1)
        main_container.grid_columnconfigure(1, weight=0, minsize=250)
        main_container.grid_rowconfigure(0, weight=1)
        
    def import_video(self):
        """导入视频文件并添加到播放列表"""
        file_paths = filedialog.askopenfilenames(filetypes=[
            ("视频文件", "*.mp4 *.mov *.avi *.mkv *.flv *.wmv"),
            ("所有文件", "*.*")
        ])
        
        for file_path in file_paths:
            if file_path and file_path not in self.playlist:
                self.playlist.append(file_path)
                self.playlist_box.insert(tk.END, os.path.basename(file_path))
        
        # 如果是第一个视频，自动加载
        if len(self.playlist) == 1:
            self.load_video(0)
        
    def load_video(self, index):
        """加载指定索引的视频文件"""
        # 释放之前的视频资源
        if self.cap is not None:
            self.stop_video()
            self.cap.release()
            self.cap = None
        
        try:
            self.current_video_index = index
            video_path = self.playlist[index]
            
            # 打开视频文件
            self.cap = cv2.VideoCapture(video_path)
            if not self.cap.isOpened():
                raise Exception(f"无法打开视频文件: {video_path}")
            
            # 获取视频信息
            self.video_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.video_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            self.video_fps = self.cap.get(cv2.CAP_PROP_FPS) or 30.0
            
            # 重置播放状态
            self.current_frame_num = 0
            self.is_playing = False
            
            # 更新进度条
            self.progress_bar.config(to=self.total_frames)
            self.progress_bar.set(0)
            
            # 更新窗口标题
            self.root.title(f"桌面视频播放器 - {os.path.basename(video_path)}")
            
            # 更新播放列表选择
            self.playlist_box.selection_clear(0, tk.END)
            self.playlist_box.selection_set(index)
            self.playlist_box.see(index)
            
            # 更新播放按钮状态
            self.play_pause_btn.config(text="播放")
            
            # 显示第一帧
            self.show_first_frame()
            
        except Exception as e:
            messagebox.showerror("错误", f"加载视频失败: {str(e)}")
            self.cap = None
        
    def show_first_frame(self):
        """显示视频的第一帧"""
        if self.cap is not None:
            # 移动到第一帧
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            
            # 读取第一帧
            ret, frame = self.cap.read()
            if ret:
                # 转换为RGB格式
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # 按比例调整大小
                frame = self.resize_frame(frame)
                
                # 转换为ImageTk格式
                image = Image.fromarray(frame)
                self.current_frame = ImageTk.PhotoImage(image=image)
                
                # 显示帧
                self.video_label.config(image=self.current_frame)
        
    def resize_frame(self, frame):
        """按比例调整帧大小以适应视频窗口"""
        # 获取窗口尺寸
        window_width = self.video_frame.winfo_width()
        window_height = self.video_frame.winfo_height()
        
        if window_width <= 0 or window_height <= 0:
            return frame
        
        # 获取帧尺寸
        frame_height, frame_width = frame.shape[:2]
        
        # 计算缩放比例
        scale_width = window_width / frame_width
        scale_height = window_height / frame_height
        scale = min(scale_width, scale_height)
        
        # 计算新尺寸
        new_width = int(frame_width * scale)
        new_height = int(frame_height * scale)
        
        # 调整帧大小
        return cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_AREA)
        
    def play_pause(self):
        """播放/暂停视频"""
        if self.cap is None:
            messagebox.showwarning("警告", "请先导入视频文件")
            return
        
        self.is_playing = not self.is_playing
        
        if self.is_playing:
            self.play_pause_btn.config(text="暂停")
            self.play_video()
        else:
            self.play_pause_btn.config(text="播放")
        
    def play_video(self):
        """播放视频的主要循环"""
        if self.cap is None or not self.is_playing:
            return
        
        try:
            start_time = time.time()
            
            # 读取下一帧
            ret, frame = self.cap.read()
            
            if ret:
                # 转换为RGB格式
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # 按比例调整大小
                frame = self.resize_frame(frame)
                
                # 转换为ImageTk格式
                image = Image.fromarray(frame)
                self.current_frame = ImageTk.PhotoImage(image=image)
                
                # 显示帧
                self.video_label.config(image=self.current_frame)
                
                # 更新当前帧位置
                self.current_frame_num = int(self.cap.get(cv2.CAP_PROP_POS_FRAMES))
                self.progress_bar.set(self.current_frame_num)
                
                # 计算延迟时间以保持正确的帧率
                elapsed_time = time.time() - start_time
                delay = max(1, int(1000 / self.video_fps - elapsed_time * 1000))
                
                # 继续播放下一帧
                self.root.after(delay, self.play_video)
                
            else:
                # 视频播放完毕
                self.stop_video()
                # 自动播放下一个视频
                self.next_video()
                
        except Exception as e:
            messagebox.showerror("错误", f"播放视频失败: {str(e)}")
            self.stop_video()
        
    def stop_video(self):
        """停止视频播放"""
        self.is_playing = False
        self.play_pause_btn.config(text="播放")
        
    def seek(self, value):
        """跳转到视频的指定位置"""
        if self.cap is not None:
            try:
                # 跳转到指定帧
                frame_num = int(float(value))
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
                
                # 更新当前帧位置
                self.current_frame_num = frame_num
                
                # 显示跳转后的帧
                ret, frame = self.cap.read()
                if ret:
                    # 转换为RGB格式
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    
                    # 按比例调整大小
                    frame = self.resize_frame(frame)
                    
                    # 转换为ImageTk格式
                    image = Image.fromarray(frame)
                    self.current_frame = ImageTk.PhotoImage(image=image)
                    
                    # 显示帧
                    self.video_label.config(image=self.current_frame)
                    
            except Exception as e:
                messagebox.showerror("错误", f"跳转失败: {str(e)}")
        
    def previous_video(self):
        """播放上一个视频"""
        if len(self.playlist) > 1:
            new_index = (self.current_video_index - 1) % len(self.playlist)
            self.load_video(new_index)
        elif len(self.playlist) == 1:
            messagebox.showinfo("提示", "只有一个视频文件")
        else:
            messagebox.showwarning("警告", "请先导入视频文件")
        
    def next_video(self):
        """播放下一个视频"""
        if len(self.playlist) > 1:
            new_index = (self.current_video_index + 1) % len(self.playlist)
            self.load_video(new_index)
        elif len(self.playlist) == 1:
            messagebox.showinfo("提示", "只有一个视频文件")
        else:
            messagebox.showwarning("警告", "请先导入视频文件")
        
    def play_selected(self, event):
        """播放列表中选择的视频"""
        selection = self.playlist_box.curselection()
        if selection:
            index = selection[0]
            self.load_video(index)

if __name__ == "__main__":
    root = tk.Tk()
    app = VideoPlayer(root)
    root.mainloop()