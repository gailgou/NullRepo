const { app, BrowserWindow, ipcMain, dialog } = require('electron');
const path = require('path');
const fs = require('fs');

app.disableHardwareAcceleration();
app.commandLine.appendSwitch('disable-gpu');
app.commandLine.appendSwitch('disable-software-rasterizer');

let mainWindow;

const dataPath = path.join(app.getPath('userData'), 'phonebook-data.json');

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false
    }
  });

  const isDev = process.env.NODE_ENV === 'development';
  if (isDev) {
    mainWindow.loadURL('http://localhost:3000');
    mainWindow.webContents.openDevTools();
  } else {
    mainWindow.loadFile(path.join(__dirname, '../../dist/index.html'));
  }

  mainWindow.on('closed', function () {
    mainWindow = null;
  });
}

app.on('ready', createWindow);

app.on('window-all-closed', function () {
  if (process.platform !== 'darwin') app.quit();
});

app.on('activate', function () {
  if (mainWindow === null) createWindow();
});

function readData() {
  try {
    if (fs.existsSync(dataPath)) {
      const data = fs.readFileSync(dataPath, 'utf-8');
      return JSON.parse(data);
    }
  } catch (error) {
    console.error('读取数据失败:', error);
  }
  return { contacts: [], groups: [] };
}

function writeData(data) {
  try {
    const dir = path.dirname(dataPath);
    if (!fs.existsSync(dir)) {
      fs.mkdirSync(dir, { recursive: true });
    }
    fs.writeFileSync(dataPath, JSON.stringify(data, null, 2), 'utf-8');
    return true;
  } catch (error) {
    console.error('写入数据失败:', error);
    return false;
  }
}

ipcMain.handle('get-all-data', () => {
  return readData();
});

ipcMain.handle('save-all-data', (event, data) => {
  return writeData(data);
});

ipcMain.handle('export-data', async () => {
  const result = await dialog.showSaveDialog(mainWindow, {
    title: '导出通讯录数据',
    defaultPath: path.join(app.getPath('documents'), `phonebook-backup-${new Date().toISOString().slice(0, 10)}.json`),
    filters: [
      { name: 'JSON 文件', extensions: ['json'] },
      { name: '所有文件', extensions: ['*'] }
    ]
  });

  if (result.canceled) {
    return { success: false, message: '用户取消导出' };
  }

  try {
    const data = readData();
    fs.writeFileSync(result.filePath, JSON.stringify(data, null, 2), 'utf-8');
    return { success: true, message: '导出成功' };
  } catch (error) {
    console.error('导出数据失败:', error);
    return { success: false, message: `导出失败: ${error.message}` };
  }
});

ipcMain.handle('import-data', async () => {
  const result = await dialog.showOpenDialog(mainWindow, {
    title: '导入通讯录数据',
    filters: [
      { name: 'JSON 文件', extensions: ['json'] },
      { name: '所有文件', extensions: ['*'] }
    ],
    properties: ['openFile']
  });

  if (result.canceled || result.filePaths.length === 0) {
    return { success: false, message: '用户取消导入' };
  }

  try {
    const fileContent = fs.readFileSync(result.filePaths[0], 'utf-8');
    const data = JSON.parse(fileContent);
    
    if (!data.contacts || !data.groups) {
      return { success: false, message: '无效的数据格式，缺少必要的字段' };
    }
    
    const currentData = readData();
    
    const mergedGroups = [...currentData.groups];
    const groupMap = new Map();
    
    currentData.groups.forEach(g => groupMap.set(g.id, g));
    data.groups.forEach(g => {
      if (!groupMap.has(g.id)) {
        mergedGroups.push(g);
        groupMap.set(g.id, g);
      }
    });
    
    const mergedContacts = [...currentData.contacts];
    const contactMap = new Map();
    
    currentData.contacts.forEach(c => contactMap.set(c.id, c));
    data.contacts.forEach(c => {
      if (!contactMap.has(c.id)) {
        mergedContacts.push(c);
        contactMap.set(c.id, c);
      }
    });
    
    const mergedData = {
      contacts: mergedContacts,
      groups: mergedGroups
    };
    
    writeData(mergedData);
    
    return { 
      success: true, 
      message: `导入成功，新增了 ${data.contacts.length} 个联系人和 ${data.groups.length} 个分组`,
      data: mergedData
    };
  } catch (error) {
    console.error('导入数据失败:', error);
    return { success: false, message: `导入失败: ${error.message}` };
  }
});

ipcMain.handle('backup-data', async () => {
  const result = await dialog.showSaveDialog(mainWindow, {
    title: '备份通讯录数据',
    defaultPath: path.join(app.getPath('documents'), `phonebook-backup-${new Date().toISOString().slice(0, 10)}-${Date.now()}.json`),
    filters: [
      { name: 'JSON 文件', extensions: ['json'] },
      { name: '所有文件', extensions: ['*'] }
    ]
  });

  if (result.canceled) {
    return { success: false, message: '用户取消备份' };
  }

  try {
    const data = readData();
    const backupData = {
      ...data,
      backupTime: new Date().toISOString(),
      version: '1.0'
    };
    fs.writeFileSync(result.filePath, JSON.stringify(backupData, null, 2), 'utf-8');
    return { success: true, message: `备份成功，文件已保存到: ${result.filePath}` };
  } catch (error) {
    console.error('备份数据失败:', error);
    return { success: false, message: `备份失败: ${error.message}` };
  }
});

ipcMain.handle('restore-data', async () => {
  const result = await dialog.showOpenDialog(mainWindow, {
    title: '恢复通讯录数据',
    filters: [
      { name: 'JSON 文件', extensions: ['json'] },
      { name: '所有文件', extensions: ['*'] }
    ],
    properties: ['openFile']
  });

  if (result.canceled || result.filePaths.length === 0) {
    return { success: false, message: '用户取消恢复' };
  }

  try {
    const fileContent = fs.readFileSync(result.filePaths[0], 'utf-8');
    const data = JSON.parse(fileContent);
    
    if (!data.contacts || !data.groups) {
      return { success: false, message: '无效的备份文件格式，缺少必要的字段' };
    }
    
    writeData({
      contacts: data.contacts,
      groups: data.groups
    });
    
    return { 
      success: true, 
      message: '恢复成功',
      data: {
        contacts: data.contacts,
        groups: data.groups
      }
    };
  } catch (error) {
    console.error('恢复数据失败:', error);
    return { success: false, message: `恢复失败: ${error.message}` };
  }
});
