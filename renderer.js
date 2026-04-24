// 番茄钟状态
const TimerState = {
  IDLE: 'idle',
  RUNNING: 'running',
  PAUSED: 'paused',
  COMPLETED: 'completed'
};

// 周期类型
const CycleType = {
  FOCUS: 'focus',
  SHORT_BREAK: 'short_break',
  LONG_BREAK: 'long_break'
};

class TomatoClock {
  constructor() {
    this.state = TimerState.IDLE;
    this.currentCycle = CycleType.FOCUS;
    this.currentRound = 1;
    this.totalRounds = 4;
    this.currentTime = 25 * 60;
    this.totalTime = 25 * 60;
    this.settings = {
      focusTime: 25 * 60,
      shortBreak: 5 * 60,
      longBreak: 10 * 60,
      longBreakInterval: 4,
      enableSound: true,
      enableNotification: true,
      soundVolume: 0.5
    };
    this.stats = {
      daily: {},
      total: { tomatoes: 0, focusMinutes: 0 },
      history: []
    };
    this.timer = null;
    
    this.bindEvents();
    this.updateUI();
    this.initAsync();
  }
  
  async initAsync() {
    try {
      await this.loadSettings();
      await this.loadStats();
      this.updateUI();
      console.log('番茄钟初始化完成');
    } catch (error) {
      console.error('异步初始化失败:', error);
    }
  }
  
  async loadSettings() {
    try {
      this.settings = await window.electronAPI.loadSettings();
      this.totalTime = this.settings.focusTime;
      this.currentTime = this.settings.focusTime;
      this.totalRounds = this.settings.longBreakInterval;
    } catch (error) {
      console.error('加载设置失败:', error);
      this.settings = {
        focusTime: 25 * 60,
        shortBreak: 5 * 60,
        longBreak: 10 * 60,
        longBreakInterval: 4,
        enableSound: true,
        enableNotification: true,
        soundVolume: 0.5
      };
    }
  }
  
  async loadStats() {
    try {
      this.stats = await window.electronAPI.loadStats();
      this.updateStatsUI();
    } catch (error) {
      console.error('加载统计数据失败:', error);
      this.stats = {
        daily: {},
        total: { tomatoes: 0, focusMinutes: 0 },
        history: []
      };
    }
  }
  
  bindEvents() {
    // 控制按钮
    const btnPlay = document.getElementById('btn-play');
    const btnReset = document.getElementById('btn-reset');
    const btnSettings = document.getElementById('btn-settings');
    
    if (btnPlay) {
      btnPlay.addEventListener('click', () => {
        console.log('点击开始/暂停按钮');
        this.toggleTimer();
      });
    } else {
      console.error('找不到开始按钮');
    }
    
    if (btnReset) {
      btnReset.addEventListener('click', () => {
        console.log('点击重置按钮');
        this.resetTimer();
      });
    } else {
      console.error('找不到重置按钮');
    }
    
    if (btnSettings) {
      btnSettings.addEventListener('click', () => {
        console.log('点击设置按钮');
        this.openSettings();
      });
    } else {
      console.error('找不到设置按钮');
    }
    
    // 窗口控制
    const btnMinimize = document.getElementById('btn-minimize');
    const btnClose = document.getElementById('btn-close');
    
    if (btnMinimize) {
      btnMinimize.addEventListener('click', () => {
        console.log('点击最小化按钮');
        if (window.electronAPI && window.electronAPI.minimizeWindow) {
          window.electronAPI.minimizeWindow();
        } else {
          console.warn('electronAPI不可用');
        }
      });
    }
    
    if (btnClose) {
      btnClose.addEventListener('click', () => {
        console.log('点击关闭按钮');
        if (window.electronAPI && window.electronAPI.hideWindow) {
          window.electronAPI.hideWindow();
        } else {
          console.warn('electronAPI不可用');
        }
      });
    }
    
    // 设置面板
    const btnCloseSettings = document.getElementById('btn-close-settings');
    const btnSaveSettings = document.getElementById('btn-save-settings');
    
    if (btnCloseSettings) {
      btnCloseSettings.addEventListener('click', () => {
        console.log('点击关闭设置按钮');
        this.closeSettings();
      });
    } else {
      console.error('找不到关闭设置按钮');
    }
    
    if (btnSaveSettings) {
      btnSaveSettings.addEventListener('click', () => {
        console.log('点击保存设置按钮');
        this.saveSettings();
      });
    } else {
      console.error('找不到保存设置按钮');
    }
    
    // 统计面板
    const btnCloseStats = document.getElementById('btn-close-stats');
    if (btnCloseStats) {
      btnCloseStats.addEventListener('click', () => {
        console.log('点击关闭统计按钮');
        this.closeStats();
      });
    } else {
      console.error('找不到关闭统计按钮');
    }
    
    console.log('所有事件绑定完成');
  }
  
  toggleTimer() {
    if (this.state === TimerState.RUNNING) {
      this.pauseTimer();
    } else {
      this.startTimer();
    }
  }
  
  startTimer() {
    if (this.state === TimerState.RUNNING) return;
    
    this.state = TimerState.RUNNING;
    this.updatePlayButton();
    
    this.timer = setInterval(() => {
      if (this.currentTime > 0) {
        this.currentTime--;
        this.updateTimerDisplay();
      } else {
        this.completeCycle();
      }
    }, 1000);
  }
  
  pauseTimer() {
    if (this.state !== TimerState.RUNNING) return;
    
    this.state = TimerState.PAUSED;
    clearInterval(this.timer);
    this.timer = null;
    this.updatePlayButton();
  }
  
  resetTimer() {
    this.pauseTimer();
    this.currentTime = this.totalTime;
    this.state = TimerState.IDLE;
    this.updateUI();
  }
  
  async completeCycle() {
    clearInterval(this.timer);
    this.timer = null;
    this.state = TimerState.COMPLETED;
    
    // 如果是专注周期，记录统计数据
    if (this.currentCycle === CycleType.FOCUS) {
      try {
        this.stats = await window.electronAPI.completeTomato();
        this.updateStatsUI();
      } catch (error) {
        console.error('记录番茄钟失败:', error);
      }
    }
    
    // 触发提醒
    this.triggerReminder();
    
    // 切换到下一个周期
    this.nextCycle();
  }
  
  nextCycle() {
    if (this.currentCycle === CycleType.FOCUS) {
      // 专注结束，判断是短休息还是长休息
      if (this.currentRound >= this.totalRounds) {
        this.currentCycle = CycleType.LONG_BREAK;
        this.totalTime = this.settings.longBreak;
        this.currentRound = 1;
      } else {
        this.currentCycle = CycleType.SHORT_BREAK;
        this.totalTime = this.settings.shortBreak;
      }
    } else {
      // 休息结束，开始下一轮专注
      this.currentCycle = CycleType.FOCUS;
      this.totalTime = this.settings.focusTime;
      this.currentRound++;
    }
    
    this.currentTime = this.totalTime;
    this.state = TimerState.IDLE;
    this.updateUI();
  }
  
  triggerReminder() {
    // 音效提醒
    if (this.settings.enableSound) {
      this.playAlertSound();
    }
    
    // 弹窗提醒
    if (this.settings.enableNotification) {
      this.showNotification();
    }
  }
  
  playAlertSound() {
    // 使用 Web Audio API 生成简单的提示音
    try {
      const audioContext = new (window.AudioContext || window.webkitAudioContext)();
      const oscillator = audioContext.createOscillator();
      const gainNode = audioContext.createGain();
      
      oscillator.connect(gainNode);
      gainNode.connect(audioContext.destination);
      
      oscillator.type = 'sine';
      oscillator.frequency.setValueAtTime(800, audioContext.currentTime);
      
      gainNode.gain.setValueAtTime(this.settings.soundVolume, audioContext.currentTime);
      gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);
      
      oscillator.start(audioContext.currentTime);
      oscillator.stop(audioContext.currentTime + 0.5);
      
      // 播放三次
      setTimeout(() => this.playSingleBeep(audioContext), 600);
      setTimeout(() => this.playSingleBeep(audioContext), 1200);
    } catch (error) {
      console.error('播放提示音失败:', error);
    }
  }
  
  playSingleBeep(audioContext) {
    const oscillator = audioContext.createOscillator();
    const gainNode = audioContext.createGain();
    
    oscillator.connect(gainNode);
    gainNode.connect(audioContext.destination);
    
    oscillator.type = 'sine';
    oscillator.frequency.setValueAtTime(800, audioContext.currentTime);
    
    gainNode.gain.setValueAtTime(this.settings.soundVolume, audioContext.currentTime);
    gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);
    
    oscillator.start(audioContext.currentTime);
    oscillator.stop(audioContext.currentTime + 0.5);
  }
  
  showNotification() {
    let message = '';
    if (this.currentCycle === CycleType.FOCUS) {
      message = '专注时间结束！休息一下吧~';
    } else {
      message = '休息时间结束！准备开始新的专注~';
    }
    
    // 简单的弹窗提醒
    alert(message);
  }
  
  updateUI() {
    this.updateTimerDisplay();
    this.updateStatusLabel();
    this.updateCycleInfo();
    this.updatePlayButton();
    this.updateBackground();
  }
  
  updateTimerDisplay() {
    const minutes = Math.floor(this.currentTime / 60);
    const seconds = this.currentTime % 60;
    const display = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
    
    document.getElementById('timer-display').textContent = display;
    
    // 更新进度环
    this.updateProgressRing();
  }
  
  updateProgressRing() {
    const progressCircle = document.getElementById('progress-ring-circle');
    const radius = progressCircle.r.baseVal.value;
    const circumference = radius * 2 * Math.PI;
    
    progressCircle.style.strokeDasharray = `${circumference} ${circumference}`;
    
    const progress = this.currentTime / this.totalTime;
    const offset = circumference - (progress * circumference);
    progressCircle.style.strokeDashoffset = offset;
  }
  
  updateStatusLabel() {
    const statusLabel = document.getElementById('status-label');
    
    switch (this.currentCycle) {
      case CycleType.FOCUS:
        statusLabel.textContent = '专注模式';
        break;
      case CycleType.SHORT_BREAK:
        statusLabel.textContent = '短休息';
        break;
      case CycleType.LONG_BREAK:
        statusLabel.textContent = '长休息';
        break;
    }
  }
  
  updateCycleInfo() {
    const cycleCount = document.querySelector('.cycle-count');
    const cycleTotal = document.querySelector('.cycle-total');
    
    cycleCount.textContent = `第 ${this.currentRound} 轮`;
    cycleTotal.textContent = `${this.totalRounds} 轮`;
  }
  
  updatePlayButton() {
    const playButton = document.getElementById('btn-play');
    
    if (this.state === TimerState.RUNNING) {
      playButton.classList.add('playing');
    } else {
      playButton.classList.remove('playing');
    }
  }
  
  updateBackground() {
    const appContainer = document.querySelector('.app-container');
    
    // 移除所有模式类
    appContainer.classList.remove('break-mode', 'long-break-mode');
    
    // 添加当前模式类
    if (this.currentCycle === CycleType.SHORT_BREAK) {
      appContainer.classList.add('break-mode');
    } else if (this.currentCycle === CycleType.LONG_BREAK) {
      appContainer.classList.add('long-break-mode');
    }
  }
  
  updateStatsUI() {
    if (!this.stats) return;
    
    const today = new Date().toISOString().split('T')[0];
    const todayStats = this.stats.daily[today] || { tomatoes: 0, focusMinutes: 0 };
    
    document.getElementById('today-tomatoes').textContent = todayStats.tomatoes;
    document.getElementById('today-minutes').textContent = Math.round(todayStats.focusMinutes);
    document.getElementById('total-tomatoes').textContent = this.stats.total.tomatoes;
    document.getElementById('total-minutes').textContent = Math.round(this.stats.total.focusMinutes);
  }
  
  openSettings() {
    // 填充设置表单
    document.getElementById('focus-time').value = this.settings.focusTime / 60;
    document.getElementById('short-break').value = this.settings.shortBreak / 60;
    document.getElementById('long-break').value = this.settings.longBreak / 60;
    document.getElementById('long-break-interval').value = this.settings.longBreakInterval;
    document.getElementById('enable-sound').checked = this.settings.enableSound;
    document.getElementById('enable-notification').checked = this.settings.enableNotification;
    
    // 显示设置面板
    document.getElementById('settings-panel').classList.add('active');
  }
  
  closeSettings() {
    document.getElementById('settings-panel').classList.remove('active');
  }
  
  async saveSettings() {
    const newSettings = {
      focusTime: parseInt(document.getElementById('focus-time').value) * 60,
      shortBreak: parseInt(document.getElementById('short-break').value) * 60,
      longBreak: parseInt(document.getElementById('long-break').value) * 60,
      longBreakInterval: parseInt(document.getElementById('long-break-interval').value),
      enableSound: document.getElementById('enable-sound').checked,
      enableNotification: document.getElementById('enable-notification').checked,
      soundVolume: this.settings.soundVolume
    };
    
    try {
      await window.electronAPI.saveSettings(newSettings);
      this.settings = newSettings;
      this.totalRounds = newSettings.longBreakInterval;
      
      // 如果当前没有运行，更新时间
      if (this.state === TimerState.IDLE) {
        if (this.currentCycle === CycleType.FOCUS) {
          this.totalTime = newSettings.focusTime;
        } else if (this.currentCycle === CycleType.SHORT_BREAK) {
          this.totalTime = newSettings.shortBreak;
        } else {
          this.totalTime = newSettings.longBreak;
        }
        this.currentTime = this.totalTime;
        this.updateUI();
      }
      
      this.closeSettings();
      alert('设置已保存！');
    } catch (error) {
      console.error('保存设置失败:', error);
      alert('保存设置失败，请重试！');
    }
  }
  
  openStats() {
    this.updateStatsUI();
    document.getElementById('stats-panel').classList.add('active');
  }
  
  closeStats() {
    document.getElementById('stats-panel').classList.remove('active');
  }
}

// 初始化番茄钟
document.addEventListener('DOMContentLoaded', () => {
  new TomatoClock();
});
