-- 视频播放器 AppleScript 启动脚本
-- 可以使用 Automator 将此脚本转换为 Mac 应用程序

on run
    set scriptPath to POSIX path of (path to me)
    set scriptFolder to POSIX path of (container of (path to me))
    
    -- 切换到脚本所在目录
    tell application "Terminal"
        activate
        do script "cd \"" & scriptFolder & "\" && python3 video_player.py"
    end tell
end run