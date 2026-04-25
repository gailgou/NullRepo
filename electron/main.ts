import { app, BrowserWindow, ipcMain, screen, Notification } from 'electron'
import path from 'path'
import Store from 'electron-store'

const store = new Store()

let mainWindow: BrowserWindow | null = null
let reminderWindows: Map<string, BrowserWindow> = new Map()

function createMainWindow() {
  const { width, height } = screen.getPrimaryDisplay().workAreaSize
  
  mainWindow = new BrowserWindow({
    width: 800,
    height: 600,
    x: Math.floor(width / 2 - 400),
    y: Math.floor(height / 2 - 300),
    frame: false,
    transparent: true,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js'),
    },
    alwaysOnTop: false,
    resizable: true,
    skipTaskbar: false,
  })

  if (process.env.NODE_ENV === 'development') {
    mainWindow.loadURL('http://localhost:5173')
    mainWindow.webContents.openDevTools()
  } else {
    mainWindow.loadFile(path.join(__dirname, '../dist/index.html'))
  }

  mainWindow.on('closed', () => {
    mainWindow = null
  })
}

function createReminderWindow(noteId: string, title: string, content: string) {
  const { width, height } = screen.getPrimaryDisplay().workAreaSize
  
  const reminderWindow = new BrowserWindow({
    width: 400,
    height: 200,
    x: width - 420,
    y: height - 240,
    frame: false,
    transparent: false,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
    },
    alwaysOnTop: true,
    resizable: false,
  })

  reminderWindow.loadFile(path.join(__dirname, '../dist/reminder.html'))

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
