import { app, BrowserWindow, ipcMain, screen, Notification } from 'electron'
import * as path from 'path'
import * as url from 'url'
import Store from 'electron-store'

const store = new Store()

let mainWindow: BrowserWindow | null = null
let reminderWindows: Map<string, BrowserWindow> = new Map()

const isDev = process.env.NODE_ENV === 'development' || !app.isPackaged

function getViteDevUrl() {
  return 'http://localhost:5175'
}

function getFilePath(relativePath: string) {
  if (isDev) {
    return path.join(process.cwd(), relativePath)
  }
  return path.join(__dirname, relativePath)
}

function createMainWindow() {
  const { width, height } = screen.getPrimaryDisplay().workAreaSize
  
  mainWindow = new BrowserWindow({
    width: 1000,
    height: 700,
    x: Math.floor(width / 2 - 500),
    y: Math.floor(height / 2 - 350),
    frame: false,
    transparent: false,
    backgroundColor: '#f5f5f5',
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js'),
      devTools: true,
    },
    alwaysOnTop: false,
    resizable: true,
    minWidth: 800,
    minHeight: 500,
    skipTaskbar: false,
    titleBarStyle: 'hidden',
  })

  if (isDev) {
    console.log('🚀 开发模式，加载 Vite 服务器:', getViteDevUrl())
    mainWindow.loadURL(getViteDevUrl())
    mainWindow.webContents.openDevTools({ mode: 'detach' })
  } else {
    const indexPath = path.join(__dirname, '../dist/index.html')
    console.log('📦 生产模式，加载文件:', indexPath)
    mainWindow.loadFile(indexPath)
  }

  mainWindow.on('closed', () => {
    mainWindow = null
  })

  mainWindow.webContents.on('did-fail-load', (event, errorCode, errorDescription) => {
    console.error('❌ 页面加载失败:', errorCode, errorDescription)
    if (isDev) {
      setTimeout(() => {
        mainWindow?.reload()
      }, 2000)
    }
  })
}

function createReminderWindow(noteId: string, title: string, content: string) {
  const { width, height } = screen.getPrimaryDisplay().workAreaSize
  
  const reminderWindow = new BrowserWindow({
    width: 400,
    height: 200,
    x: width - 420,
    y: height - 240,
    frame: true,
    transparent: false,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
    },
    alwaysOnTop: true,
    resizable: false,
  })

  if (isDev) {
    reminderWindow.loadURL(getViteDevUrl() + '/reminder.html')
  } else {
    reminderWindow.loadFile(path.join(__dirname, '../dist/reminder.html'))
  }

  reminderWindow.once('ready-to-show', () => {
    reminderWindow.show()
    reminderWindow.webContents.send('reminder-data', { noteId, title, content })
  })

  reminderWindows.set(noteId, reminderWindow)

  reminderWindow.on('closed', () => {
    reminderWindows.delete(noteId)
  })
}

app.whenReady().then(() => {
  console.log('✅ Electron 应用已启动')
  console.log('📍 当前目录:', __dirname)
  console.log('🔧 开发模式:', isDev)
  
  createMainWindow()

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createMainWindow()
    }
  })
})

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit()
  }
})

ipcMain.handle('store-get', async (_, key) => {
  return store.get(key)
})

ipcMain.handle('store-set', async (_, key, value) => {
  return store.set(key, value)
})

ipcMain.handle('store-delete', async (_, key) => {
  return store.delete(key)
})

ipcMain.handle('store-clear', async () => {
  return store.clear()
})

ipcMain.handle('get-screen-size', async () => {
  const { width, height } = screen.getPrimaryDisplay().workAreaSize
  return { width, height }
})

ipcMain.on('show-reminder', async (_, noteId: string, title: string, content: string) => {
  createReminderWindow(noteId, title, content)
  
  if (Notification.isSupported()) {
    const notification = new Notification({
      title: `便签提醒: ${title}`,
      body: content.substring(0, 100),
    })
    notification.show()
  }
})

ipcMain.on('close-reminder', (_, noteId: string) => {
  const window = reminderWindows.get(noteId)
  if (window) {
    window.close()
  }
})

ipcMain.on('minimize-window', () => {
  mainWindow?.minimize()
})

ipcMain.on('maximize-window', () => {
  if (mainWindow?.isMaximized()) {
    mainWindow.unmaximize()
  } else {
    mainWindow?.maximize()
  }
})

ipcMain.on('close-window', () => {
  mainWindow?.close()
})
