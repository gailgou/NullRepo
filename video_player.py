import tkinter as tk
from tkinter import filedialog, messagebox
import vlc
import os
import threading
import time
import traceback

class VideoPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("视频播放器")
        self.root.geometry("1000x700")
        self.root.configure(bg="#1a1a1a")
        
        # 初始化VLC实例
        try:
            self.instance = vlc.Instance()
            self.player = self.instance.media_player_new()
            print("VLC初始化成功")
        except Exception as e:
            print(f"VLC初始化失败: {e}")
            messagebox.showerror("错误", f"VLC初始化失败: {e}")
            self.root.destroy()
            return
        
        # 播放列表
        self.playlist = []
        self.current_index = -1
        
        # 线程控制标志
        self.running = True
        
        # 创建UI
        self.create_ui()
        
        # 绑定事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # 启动时间更新线程
        self.time_update_thread = threading.Thread(target=self.update_time, daemon=True)
        self.time_update_thread.start()
        
        # 启动播放状态检查线程
        self.status_thread = threading.Thread(target=self.check_playback_status, daemon=True)
        self.status_thread.start()
        
    def create_ui(self):
        # 视频显示区域
        self.video_frame = tk.Frame(self.root, bg="#000000", relief=tk.SUNKEN)
        self.video_frame.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)
        
        # 控制栏
        control_frame = tk.Frame(self.root, bg="#2d2d2d")
        control_frame.pack(pady=10, padx=20, fill=tk.X)
        
        # 上一个按钮
        self.prev_btn = tk.Button(control_frame, text="⏮ 上一个", command=self.play_previous,
                                 bg="#3d3d3d", fg="#ffffff", relief=tk.FLAT,
                                 font=("Arial", 12), padx=15, pady=8)
        self.prev_btn.pack(side=tk.LEFT, padx=5)
        
        # 播放/暂停按钮
        self.play_pause_btn = tk.Button(control_frame, text="▶ 播放", command=self.toggle_play_pause,
                                       bg="#4CAF50", fg="#ffffff", relief=tk.FLAT,
                                       font=("Arial", 12), padx=20, pady=8)
        self.play_pause_btn.pack(side=tk.LEFT, padx=5)
        
        # 下一个按钮
        self.next_btn = tk.Button(control_frame, text="下一个 ⏭", command=self.play_next,
                                 bg="#3d3d3d", fg="#ffffff", relief=tk.FLAT,
                                 font=("Arial", 12), padx=15, pady=8)
        self.next_btn.pack(side=tk.LEFT, padx=5)
        
        # 时间显示
        self.time_label = tk.Label(control_frame, text="00:00 / 00:00", bg="#2d2d2d", fg="#ffffff",
                                  font=("Arial", 10))
        self.time_label.pack(side=tk.LEFT, padx=15)
        
        # 进度条
        self.progress_bar = tk.Scale(control_frame, from_=0, to=100, orient=tk.HORIZONTAL,
                                    command=self.seek_video, bg="#2d2d2d", fg="#4CAF50",
                                    troughcolor="#3d3d3d", sliderlength=15, length=400)
        self.progress_bar.pack(side=tk.LEFT, padx=15, fill=tk.X, expand=True)
        
        # 音量控制
        self.volume_label = tk.Label(control_frame, text="🔊", bg="#2d2d2d", fg="#ffffff",
                                     font=("Arial", 12))
        self.volume_label.pack(side=tk.LEFT, padx=5)
        
        self.volume_slider = tk.Scale(control_frame, from_=0, to=100, orient=tk.HORIZONTAL,
                                     command=self.set_volume, bg="#2d2d2d", fg="#4CAF50",
                                     troughcolor="#3d3d3d", sliderlength=15, length=100)
        self.volume_slider.set(80)
        self.volume_slider.pack(side=tk.LEFT, padx=5)
        
        # 播放列表区域
        playlist_frame = tk.Frame(self.root, bg="#2d2d2d", relief=tk.SUNKEN)
        playlist_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # 播放列表标题
        playlist_title = tk.Label(playlist_frame, text="播放列表", bg="#2d2d2d", fg="#ffffff",
                                 font=("Arial", 14, "bold"))
        playlist_title.pack(pady=10)
        
        # 播放列表列表框
        self.playlist_listbox = tk.Listbox(playlist_frame, bg="#1a1a1a", fg="#ffffff",
                                          selectbackground="#4CAF50", selectforeground="#ffffff",
                                          font=("Arial", 12), relief=tk.FLAT)
        self.playlist_listbox.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)
        self.playlist_listbox.bind("<<ListboxSelect>>", self.on_playlist_select)
        
        # 按钮栏
        button_frame = tk.Frame(self.root, bg="#2d2d2d")
        button_frame.pack(pady=10, padx=20, fill=tk.X)
        
        # 添加视频按钮
        self.add_btn = tk.Button(button_frame, text="📁 添加视频", command=self.add_videos,
                                bg="#3d3d3d", fg="#ffffff", relief=tk.FLAT,
                                font=("Arial", 12), padx=15, pady=8)
        self.add_btn.pack(side=tk.LEFT, padx=5)
        
        # 清空播放列表按钮
        self.clear_btn = tk.Button(button_frame, text="🗑 清空列表", command=self.clear_playlist,
                                  bg="#f44336", fg="#ffffff", relief=tk.FLAT,
                                  font=("Arial", 12), padx=15, pady=8)
        self.clear_btn.pack(side=tk.LEFT, padx=5)
        
        # 当前播放文件显示
        self.current_file_label = tk.Label(self.root, text="当前播放: 无", bg="#1a1a1a", fg="#ffffff",
                                          font=("Arial", 10))
        self.current_file_label.pack(pady=5)
        
    def add_videos(self):
        files = filedialog.askopenfilenames(
            title="选择视频文件",
            filetypes=[("视频文件", "*.mp4 *.mov *.avi *.mkv *.flv *.wmv *.mpeg *.mpg *.webm"),
                      ("所有文件", "*.*")]
        )
        
        for file in files:
            if file not in self.playlist:
                self.playlist.append(file)
                filename = os.path.basename(file)
                self.playlist_listbox.insert(tk.END, filename)
        
    def clear_playlist(self):
        if messagebox.askyesno("确认清空", "确定要清空播放列表吗？"):
            self.playlist.clear()
            self.playlist_listbox.delete(0, tk.END)
            self.stop_playback()
            self.current_file_label.config(text="当前播放: 无")
            self.time_label.config(text="00:00 / 00:00")
            self.progress_bar.set(0)
            self.current_index = -1
            self.play_pause_btn.config(text="▶ 播放", bg="#4CAF50")
            
    def on_playlist_select(self, event):
        selection = self.playlist_listbox.curselection()
        if selection:
            index = selection[0]
            self.play_video(index)
            
    def play_video(self, index):
        try:
            if 0 <= index < len(self.playlist):
                self.current_index = index
                file_path = self.playlist[index]
                
                print(f"开始播放: {file_path}")
                
                # 停止当前播放
                self.stop_playback()
                
                # 创建新的媒体
                media = self.instance.media_new(file_path)
                if not media:
                    raise Exception("无法创建媒体对象")
                    
                # 添加媒体选项
                media.add_option(':no-audio')  # 暂时禁用音频以测试
                
                self.player.set_media(media)
                
                # 设置视频输出窗口 - 适配MacOS
                try:
                    # 尝试MacOS方式
                    self.player.set_nsobject(self.video_frame.winfo_id())
                    print("已设置视频输出窗口 (MacOS)")
                except AttributeError:
                    # 如果不支持set_nsobject，尝试其他方式
                    try:
                        self.player.set_hwnd(self.video_frame.winfo_id())
                        print("已设置视频输出窗口 (Windows)")
                    except AttributeError:
                        try:
                            self.player.set_xwindow(self.video_frame.winfo_id())
                            print("已设置视频输出窗口 (Linux)")
                        except Exception as e:
                            print(f"警告: 无法设置视频输出窗口: {e}")
                
                # 开始播放
                result = self.player.play()
                print(f"播放命令返回: {result}")
                
                if result == -1:
                    raise Exception("无法开始播放")
                    
                # 等待一小段时间确保播放开始
                time.sleep(0.1)
                
                # 检查播放状态
                if self.player.is_playing():
                    print("播放成功开始")
                    self.play_pause_btn.config(text="⏸ 暂停", bg="#FF9800")
                    
                    # 更新当前文件显示
                    filename = os.path.basename(file_path)
                    self.current_file_label.config(text=f"当前播放: {filename}")
                    
                    # 高亮播放列表中的当前项
                    self.playlist_listbox.selection_clear(0, tk.END)
                    self.playlist_listbox.selection_set(index)
                    self.playlist_listbox.see(index)
                else:
                    raise Exception("播放未能成功开始")
                
        except Exception as e:
            print(f"播放视频出错: {e}")
            traceback.print_exc()
            messagebox.showerror("播放错误", f"无法播放视频: {e}")
            
    def toggle_play_pause(self):
        try:
            if self.player.is_playing():
                self.player.pause()
                self.play_pause_btn.config(text="▶ 播放", bg="#4CAF50")
                print("已暂停")
            else:
                if self.current_index >= 0:
                    # 尝试恢复播放
                    result = self.player.play()
                    print(f"继续播放返回: {result}")
                    
                    # 等待一小段时间检查播放状态
                    time.sleep(0.1)
                    
                    if self.player.is_playing():
                        self.play_pause_btn.config(text="⏸ 暂停", bg="#FF9800")
                        print("播放已恢复")
                    else:
                        # 如果无法恢复，重新播放
                        print("无法恢复播放，尝试重新播放")
                        self.play_video(self.current_index)
                else:
                    if self.playlist:
                        self.play_video(0)
                    else:
                        messagebox.showwarning("警告", "请先添加视频到播放列表")
        except Exception as e:
            print(f"播放/暂停出错: {e}")
            traceback.print_exc()
            messagebox.showerror("控制错误", f"操作失败: {e}")
                    
    def stop_playback(self):
        if self.player.is_playing():
            self.player.stop()
            self.play_pause_btn.config(text="▶ 播放", bg="#4CAF50")
            
    def play_previous(self):
        try:
            if len(self.playlist) > 1:
                new_index = (self.current_index - 1) % len(self.playlist)
                print(f"切换到上一个视频: {new_index}")
                self.play_video(new_index)
            else:
                messagebox.showinfo("提示", "播放列表中只有一个视频")
        except Exception as e:
            print(f"切换上一个出错: {e}")
            traceback.print_exc()
            messagebox.showerror("切换错误", f"无法切换视频: {e}")
            
    def play_next(self):
        try:
            if len(self.playlist) > 1:
                new_index = (self.current_index + 1) % len(self.playlist)
                print(f"切换到下一个视频: {new_index}")
                self.play_video(new_index)
            else:
                messagebox.showinfo("提示", "播放列表中只有一个视频")
        except Exception as e:
            print(f"切换下一个出错: {e}")
            traceback.print_exc()
            messagebox.showerror("切换错误", f"无法切换视频: {e}")
            
    def seek_video(self, value):
        try:
            # 只有在有媒体加载时才允许 seek
            if self.player.is_playing() or (self.player.is_playing() == 0 and self.player.get_length() > 0):
                total_time = self.player.get_length()
                if total_time > 0:
                    seek_time = (float(value) / 100) * total_time
                    result = self.player.set_time(int(seek_time))
                    print(f"Seek到: {seek_time}, 返回: {result}")
        except Exception as e:
            print(f"Seek出错: {e}")
            traceback.print_exc()
                
    def set_volume(self, value):
        self.player.audio_set_volume(int(value))
        
    def update_time(self):
        while self.running:
            try:
                # 只有在有媒体加载时才更新时间
                if self.player.is_playing() or (self.player.get_length() > 0 and not self.player.is_playing()):
                    current_time = self.player.get_time()
                    total_time = self.player.get_length()
                    
                    if total_time > 0 and current_time != -1:
                        current_min, current_sec = divmod(current_time // 1000, 60)
                        total_min, total_sec = divmod(total_time // 1000, 60)
                        
                        time_str = f"{current_min:02d}:{current_sec:02d} / {total_min:02d}:{total_sec:02d}"
                        self.time_label.config(text=time_str)
                        
                        progress = (current_time / total_time) * 100
                        self.progress_bar.set(progress)
                time.sleep(0.1)
            except Exception as e:
                print(f"时间更新线程出错: {e}")
                traceback.print_exc()
                time.sleep(0.1)
                
    def check_playback_status(self):
        while self.running:
            try:
                # 只有在有媒体加载时才检查状态
                if self.player.is_playing() or (self.player.get_length() > 0 and not self.player.is_playing()):
                    if self.player.is_playing():
                        time.sleep(0.5)
                        if not self.player.is_playing():
                            # 检查是否真的播放完毕
                            current_time = self.player.get_time()
                            total_time = self.player.get_length()
                            if current_time >= total_time - 1000 or current_time == -1:
                                # 视频播放完毕，自动播放下一个
                                print("视频播放完毕，自动切换下一个")
                                if len(self.playlist) > 1:
                                    self.play_next()
                time.sleep(0.5)
            except Exception as e:
                print(f"状态检查线程出错: {e}")
                traceback.print_exc()
                time.sleep(0.5)
                
    def on_closing(self):
        try:
            print("正在关闭播放器...")
            self.running = False
            self.stop_playback()
            # 等待线程结束
            time.sleep(0.2)
            self.root.destroy()
            print("播放器已关闭")
        except Exception as e:
            print(f"关闭时出错: {e}")
            traceback.print_exc()
            self.root.destroy()
        
if __name__ == "__main__":
    root = tk.Tk()
    app = VideoPlayer(root)
    root.mainloop()