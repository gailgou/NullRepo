import { app, BrowserWindow, ipcMain, desktopCapturer, dialog, screen, globalShortcut } from 'electron'
import { join } from 'path'
import * as fs from 'fs'

let mainWindow: BrowserWindow | null = null
let pickerOverlayWindow: BrowserWindow | null = null
let isPicking = false

function createMainWindow() {
  mainWindow = new BrowserWindow({
    width: 900,
    height: 700,
    minWidth: 800,
    minHeight: 600,
    webPreferences: {
      preload: join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true
    },
    titleBarStyle: 'hiddenInset',
    vibrancy: 'under-window'
  })

  if (process.env.VITE_DEV_SERVER_URL) {
    mainWindow.loadURL(process.env.VITE_DEV_SERVER_URL)
    mainWindow.webContents.openDevTools()
  } else {
    mainWindow.loadFile(join(__dirname, '../dist/index.html'))
  }

  mainWindow.on('closed', () => {
    mainWindow = null
  })
}

function createPickerOverlayWindow() {
  const displays = screen.getAllDisplays()
  
  let minX = Infinity
  let minY = Infinity
  let maxX = -Infinity
  let maxY = -Infinity

  displays.forEach(display => {
    const { x, y, width, height } = display.bounds
    minX = Math.min(minX, x)
    minY = Math.min(minY, y)
    maxX = Math.max(maxX, x + width)
    maxY = Math.max(maxY, y + height)
  })

  const totalWidth = maxX - minX
  const totalHeight = maxY - minY

  pickerOverlayWindow = new BrowserWindow({
    x: minX,
    y: minY,
    width: totalWidth,
    height: totalHeight,
    frame: false,
    transparent: true,
    alwaysOnTop: true,
    resizable: false,
    movable: false,
    focusable: true,
    skipTaskbar: true,
    hasShadow: false,
    webPreferences: {
      preload: join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true
    }
  })

  pickerOverlayWindow.setIgnoreMouseEvents(false)

  if (process.env.VITE_DEV_SERVER_URL) {
    pickerOverlayWindow.loadURL(`${process.env.VITE_DEV_SERVER_URL}#/picker-overlay`)
  } else {
    pickerOverlayWindow.loadFile(join(__dirname, '../dist/index.html'), {
      hash: '/picker-overlay'
    })
  }

  pickerOverlayWindow.on('closed', () => {
    pickerOverlayWindow = null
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

app.on('will-quit', () => {
  globalShortcut.unregisterAll()
})

async function captureAllScreens() {
  const displays = screen.getAllDisplays()
  
  try {
    const sources = await desktopCapturer.getSources({
      types: ['screen'],
      thumbnailSize: {
        width: 3840,
        height: 2160
      }
    })

    const captures: { displayId: number; imageData: string; bounds: any; scaleFactor: number }[] = []
    
    for (let i = 0; i < Math.min(sources.length, displays.length); i++) {
      const source = sources[i]
      const display = displays[i]
      
      if (source.thumbnail) {
        const imageData = source.thumbnail.toDataURL()
        captures.push({
          displayId: i,
          imageData,
          bounds: { ...display.bounds },
          scaleFactor: display.scaleFactor
        })
      }
    }
    
    return captures
  } catch (error) {
    console.error('Capture error:', error)
    return []
  }
}

ipcMain.handle('start-picking', async () => {
  if (isPicking) return false
  
  isPicking = true
  
  if (mainWindow) {
    mainWindow.minimize()
  }
  
  if (!pickerOverlayWindow) {
    createPickerOverlayWindow()
  } else {
    pickerOverlayWindow.show()
    pickerOverlayWindow.focus()
  }

  globalShortcut.register('Escape', () => {
    stopPicking()
  })

  return true
})

ipcMain.handle('stop-picking', async () => {
  stopPicking()
  return true
})

function stopPicking() {
  isPicking = false

  globalShortcut.unregister('Escape')

  if (pickerOverlayWindow && !pickerOverlayWindow.isDestroyed()) {
    pickerOverlayWindow.hide()
  }

  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.restore()
    mainWindow.focus()
  }
}

ipcMain.handle('capture-and-get-color', async () => {
  const cursorPos = screen.getCursorScreenPoint()
  const displays = screen.getAllDisplays()
  
  const targetDisplay = displays.find(d => {
    const { x, y, width, height } = d.bounds
    return cursorPos.x >= x && cursorPos.x < x + width &&
           cursorPos.y >= y && cursorPos.y < y + height
  })
  
  if (!targetDisplay) return null
  
  const displaysList = await captureAllScreens()
  const targetCapture = displaysList.find((_, i) => {
    const d = displays[i]
    return d && d.id === targetDisplay.id
  }) || displaysList[0]
  
  if (!targetCapture) return null
  
  return {
    screenshot: targetCapture,
    cursorPos,
    displayBounds: targetDisplay.bounds
  }
})

ipcMain.handle('confirm-color', async (_, colorData) => {
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send('color-confirmed', colorData)
  }
  stopPicking()
  return true
})

ipcMain.handle('get-cursor-position', async () => {
  return screen.getCursorScreenPoint()
})

ipcMain.handle('capture-screen', async () => {
  return await captureAllScreens()
})

ipcMain.handle('select-image-file', async () => {
  if (!mainWindow) return null
  
  const result = await dialog.showOpenDialog(mainWindow, {
    properties: ['openFile'],
    filters: [
      { name: 'Images', extensions: ['jpg', 'jpeg', 'png', 'gif', 'webp', 'bmp'] }
    ]
  })

  if (!result.canceled && result.filePaths.length > 0) {
    const filePath = result.filePaths[0]
    return filePath
  }
  return null
})

ipcMain.handle('read-file-as-base64', async (_, filePath: string) => {
  try {
    const buffer = fs.readFileSync(filePath)
    const base64 = buffer.toString('base64')
    const ext = filePath.split('.').pop()?.toLowerCase() || 'png'
    const mimeTypes: Record<string, string> = {
      'jpg': 'image/jpeg',
      'jpeg': 'image/jpeg',
      'png': 'image/png',
      'gif': 'image/gif',
      'webp': 'image/webp',
      'bmp': 'image/bmp'
    }
    const mimeType = mimeTypes[ext] || 'image/png'
    return `data:${mimeType};base64,${base64}`
  } catch (error) {
    return null
  }
})

ipcMain.handle('save-file-dialog', async (_, defaultName: string) => {
  if (!mainWindow) return null
  
  const result = await dialog.showSaveDialog(mainWindow, {
    defaultPath: defaultName,
    filters: [
      { name: 'JSON', extensions: ['json'] },
      { name: 'CSS', extensions: ['css'] },
      { name: 'All Files', extensions: ['*'] }
    ]
  })

  if (!result.canceled && result.filePath) {
    return result.filePath
  }
  return null
})

ipcMain.handle('write-file', async (_, filePath: string, content: string) => {
  try {
    fs.writeFileSync(filePath, content, 'utf-8')
    return { success: true }
  } catch (error) {
    return { success: false, error: (error as Error).message }
  }
})
