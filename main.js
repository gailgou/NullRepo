const { app, BrowserWindow, ipcMain, dialog } = require('electron');
const path = require('path');
const fs = require('fs');

function createWindow() {
  const mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 1000,
    minHeight: 700,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    },
    title: '图片马赛克工具',
    icon: path.join(__dirname, 'assets', 'icon.png')
  });

  mainWindow.loadFile('index.html');

  // 开发环境下打开开发者工具
  if (process.env.NODE_ENV === 'development') {
    mainWindow.webContents.openDevTools();
  }
}

app.whenReady().then(() => {
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

// 处理图片打开对话框
ipcMain.handle('dialog:openImage', async () => {
  const result = await dialog.showOpenDialog({
    properties: ['openFile'],
    filters: [
      { name: '图片文件', extensions: ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp', 'tiff'] },
      { name: '所有文件', extensions: ['*'] }
    ]
  });
  return result;
});

// 处理图片保存对话框
ipcMain.handle('dialog:saveImage', async (event, defaultPath) => {
  const result = await dialog.showSaveDialog({
    title: '保存图片',
    defaultPath: defaultPath || 'untitled.png',
    filters: [
      { name: 'PNG图片', extensions: ['png'] },
      { name: 'JPEG图片', extensions: ['jpg', 'jpeg'] },
      { name: 'WEBP图片', extensions: ['webp'] }
    ]
  });
  return result;
});

// 处理文件读取
ipcMain.handle('file:read', async (event, filePath) => {
  try {
    const data = fs.readFileSync(filePath);
    return { success: true, data: data.toString('base64') };
  } catch (error) {
    return { success: false, error: error.message };
  }
});

// 处理文件写入
ipcMain.handle('file:write', async (event, filePath, base64Data) => {
  try {
    const data = Buffer.from(base64Data, 'base64');
    fs.writeFileSync(filePath, data);
    return { success: true };
  } catch (error) {
    return { success: false, error: error.message };
  }
});
