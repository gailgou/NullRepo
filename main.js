const { app, BrowserWindow, ipcMain, Menu, Tray } = require('electron');
const path = require('path');
const fs = require('fs-extra');

app.disableHardwareAcceleration();
app.commandLine.appendSwitch('disable-gpu');
app.commandLine.appendSwitch('disable-software-rasterizer');

let mainWindow;
let tray;

// 应用数据目录（延迟初始化）
let appDataPath, settingsPath, statsPath;

// 内存存储作为备选
let memorySettings = null;
let memoryStats = null;

// 初始化数据目录
function initDataDir() {
  try {
    appDataPath = path.join(app.getPath('userData'), 'TomatoClock');
    settingsPath = path.join(appDataPath, 'settings.json');
    statsPath = path.join(appDataPath, 'statistics.json');
    fs.ensureDirSync(appDataPath);
    console.log('数据目录初始化成功:', appDataPath);
  } catch (error) {
    console.warn('无法创建数据目录，使用临时存储:', error.message);
    // 使用内存存储作为备选
    appDataPath = null;
    settingsPath = null;
    statsPath = null;
  }
}

// 默认设置
const defaultSettings = {
  focusTime: 25 * 60,
  shortBreak: 5 * 60,
  longBreak: 10 * 60,
  longBreakInterval: 4,
  enableSound: true,
  enableNotification: true,
  soundVolume: 0.5
};

// 加载设置
function loadSettings() {
  // 如果使用内存存储
  if (memorySettings) {
    return { ...defaultSettings, ...memorySettings };
  }
  
  // 如果数据目录可用
  if (settingsPath && fs.existsSync(settingsPath)) {
    try {
      const data = fs.readJsonSync(settingsPath);
      memorySettings = data;
      return { ...defaultSettings, ...data };
    } catch (err) {
      console.error('加载设置失败:', err);
    }
  }
  
  // 返回默认设置并初始化内存存储
  memorySettings = { ...defaultSettings };
  return memorySettings;
}

// 保存设置
function saveSettings(settings) {
  // 更新内存存储
  memorySettings = { ...settings };
  
  // 如果数据目录可用，也保存到文件
  if (settingsPath) {
    try {
      fs.writeJsonSync(settingsPath, settings);
      console.log('设置已保存到文件');
    } catch (err) {
      console.error('保存设置到文件失败:', err);
    }
  }
}

// 加载统计数据
function loadStats() {
  // 如果使用内存存储
  if (memoryStats) {
    return { ...memoryStats };
  }
  
  // 如果数据目录可用
  if (statsPath && fs.existsSync(statsPath)) {
    try {
      const data = fs.readJsonSync(statsPath);
      memoryStats = data;
      return { ...data };
    } catch (err) {
      console.error('加载统计数据失败:', err);
    }
  }
  
  // 返回默认统计数据并初始化内存存储
  memoryStats = {
    daily: {},
    total: {
      tomatoes: 0,
      focusMinutes: 0
    },
    history: []
  };
  return { ...memoryStats };
}

// 保存统计数据
function saveStats(stats) {
  // 更新内存存储
  memoryStats = { ...stats };
  
  // 如果数据目录可用，也保存到文件
  if (statsPath) {
    try {
      fs.writeJsonSync(statsPath, stats);
      console.log('统计数据已保存到文件');
    } catch (err) {
      console.error('保存统计数据到文件失败:', err);
    }
  }
}

// 创建主窗口
function createWindow() {
  const { screen } = require('electron');
  const primaryDisplay = screen.getPrimaryDisplay();
  const { width, height } = primaryDisplay.workAreaSize;
  
  const windowWidth = 320;
  const windowHeight = 420;
  
  const x = width - windowWidth - 20;
  const y = 20;

  mainWindow = new BrowserWindow({
    width: windowWidth,
    height: windowHeight,
    x: x,
    y: y,
    resizable: false,
    frame: false,
    transparent: true,
    alwaysOnTop: true,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js'),
      devTools: true
    }
  });

  mainWindow.loadFile('index.html');

  mainWindow.webContents.openDevTools({ mode: 'detach' });

  mainWindow.on('close', (event) => {
    if (!app.isQuiting) {
      event.preventDefault();
      mainWindow.hide();
    }
    return false;
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });

  createTray();
}

// 创建托盘
function createTray() {
  try {
    const { nativeImage } = require('electron');
    
    let trayIcon;
    const iconPath = path.join(__dirname, 'icon.png');
    
    if (fs.existsSync(iconPath)) {
      trayIcon = nativeImage.createFromPath(iconPath);
    } else {
      const iconSize = 16;
      trayIcon = nativeImage.createEmpty();
    }
    
    if (trayIcon.isEmpty()) {
      console.log('提示: 托盘图标文件不存在，跳过托盘创建');
      return;
    }
    
    tray = new Tray(trayIcon);
    
    const contextMenu = Menu.buildFromTemplate([
      { label: '显示窗口', click: () => mainWindow.show() },
      { label: '退出', click: () => {
        app.isQuiting = true;
        app.quit();
      }}
    ]);
    
    tray.setToolTip('番茄时钟');
    tray.setContextMenu(contextMenu);
    
    tray.on('click', () => {
      mainWindow.show();
    });
  } catch (error) {
    console.log('托盘创建失败:', error.message);
  }
}

// 应用准备就绪
app.whenReady().then(() => {
  // 初始化数据目录
  initDataDir();
  
  // 预加载设置和统计数据
  loadSettings();
  loadStats();
  
  createWindow();
  
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

// 所有窗口关闭时退出
app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

// IPC 通信
ipcMain.handle('load-settings', () => {
  return loadSettings();
});

ipcMain.handle('save-settings', (event, settings) => {
  saveSettings(settings);
  return true;
});

ipcMain.handle('load-stats', () => {
  return loadStats();
});

ipcMain.handle('save-stats', (event, stats) => {
  saveStats(stats);
  return true;
});

ipcMain.handle('complete-tomato', (event) => {
  const stats = loadStats();
  const today = new Date().toISOString().split('T')[0];
  
  if (!stats.daily[today]) {
    stats.daily[today] = { tomatoes: 0, focusMinutes: 0 };
  }
  
  const settings = loadSettings();
  const focusMinutes = settings.focusTime / 60;
  
  stats.daily[today].tomatoes += 1;
  stats.daily[today].focusMinutes += focusMinutes;
  
  stats.total.tomatoes += 1;
  stats.total.focusMinutes += focusMinutes;
  
  stats.history.unshift({
    date: new Date().toISOString(),
    type: 'focus',
    duration: settings.focusTime
  });
  
  // 只保留最近30天的历史记录
  if (stats.history.length > 30) {
    stats.history = stats.history.slice(0, 30);
  }
  
  saveStats(stats);
  return stats;
});

ipcMain.handle('window-hide', () => {
  if (mainWindow) {
    mainWindow.hide();
  }
  return true;
});

ipcMain.handle('window-show', () => {
  if (mainWindow) {
    mainWindow.show();
  }
  return true;
});

ipcMain.handle('window-minimize', () => {
  if (mainWindow) {
    mainWindow.minimize();
  }
  return true;
});
