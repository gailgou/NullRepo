import unittest
import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from video_player import VideoPlayer
import tkinter as tk

class TestVideoPlayer(unittest.TestCase):
    """视频播放器测试类"""
    
    def setUp(self):
        """测试前的准备工作"""
        self.root = tk.Tk()
        self.root.withdraw()  # 隐藏主窗口
        self.player = VideoPlayer(self.root)
        
    def tearDown(self):
        """测试后的清理工作"""
        self.player.on_closing()
        
    def test_initialization(self):
        """测试播放器初始化"""
        self.assertIsNotNone(self.player.instance)
        self.assertIsNotNone(self.player.player)
        self.assertEqual(self.player.playlist, [])
        self.assertEqual(self.player.current_index, -1)
        self.assertEqual(self.play_pause_btn_text(), "播放")
        
    def test_playlist_management(self):
        """测试播放列表管理功能"""
        # 测试初始状态
        self.assertEqual(len(self.player.playlist), 0)
        
        # 创建一个测试视频文件路径（实际测试时需要替换为真实视频文件）
        test_video = str(Path(__file__).parent / "test_video.mp4")
        
        # 如果测试视频存在，测试导入功能
        if os.path.exists(test_video):
            self.player.playlist.append(test_video)
            file_info = self.player.get_file_info(test_video)
            self.player.playlist_tree.insert("", tk.END, values=file_info)
            
            self.assertEqual(len(self.player.playlist), 1)
            self.assertEqual(self.player.playlist[0], test_video)
        
    def test_playback_controls(self):
        """测试播放控制功能"""
        # 测试播放/暂停按钮初始状态
        self.assertEqual(self.play_pause_btn_text(), "播放")
        
        # 测试上一个/下一个按钮初始状态（应该都是可用的）
        self.assertFalse(self.player.prev_btn.cget("state") == tk.DISABLED)
        self.assertFalse(self.player.next_btn.cget("state") == tk.DISABLED)
        
    def test_progress_and_volume(self):
        """测试进度条和音量控制"""
        # 测试初始进度
        self.assertEqual(self.player.progress_var.get(), 0.0)
        
        # 测试初始音量
        self.assertEqual(self.player.volume_var.get(), 70.0)
        
        # 测试音量设置
        self.player.set_volume(50)
        self.assertEqual(self.player.volume_var.get(), 50.0)
        
    def play_pause_btn_text(self):
        """获取播放/暂停按钮的文本"""
        return self.player.play_pause_btn.cget("text")
        
if __name__ == "__main__":
    unittest.main()