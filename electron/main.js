const { app, BrowserWindow, ipcMain, dialog } = require('electron');
const path = require('path');

const userService = require('./userService');
const teamService = require('./teamService');
const taskService = require('./taskService');
const logService = require('./logService');
const exportService = require('./exportService');

let mainWindow;

function createWindow() {
  const fs = require('fs');
  const iconPath = path.join(__dirname, '../assets/icon.png');
  
  const windowOptions = {
    width: 1200,
    height: 800,
    minWidth: 1000,
    minHeight: 700,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
    },
    title: '任务协作管理系统',
  };
  
  if (fs.existsSync(iconPath)) {
    windowOptions.icon = iconPath;
  }
  
  mainWindow = new BrowserWindow(windowOptions);

  if (process.env.NODE_ENV === 'development') {
    mainWindow.loadURL('http://localhost:3000');
    mainWindow.webContents.openDevTools();
  } else {
    mainWindow.loadFile(path.join(__dirname, '../dist/index.html'));
  }

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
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

ipcMain.handle('user:login', async (event, username, password) => {
  return userService.login(username, password);
});

ipcMain.handle('user:register', async (event, username, password, displayName) => {
  return userService.register(username, password, displayName);
});

ipcMain.handle('user:getAll', async () => {
  return { success: true, users: userService.getAllUsers() };
});

ipcMain.handle('user:getById', async (event, userId) => {
  const user = userService.getUserById(userId);
  if (user) {
    return { success: true, user };
  }
  return { success: false, message: '用户不存在' };
});

ipcMain.handle('team:getAll', async () => {
  return { success: true, teams: teamService.getTeams() };
});

ipcMain.handle('team:create', async (event, name, description, ownerId) => {
  return teamService.createTeam(name, description, ownerId);
});

ipcMain.handle('team:addMember', async (event, teamId, userId, role, operatorId) => {
  return teamService.addTeamMember(teamId, userId, role, operatorId);
});

ipcMain.handle('team:updateMemberRole', async (event, teamId, userId, role, operatorId) => {
  return teamService.updateMemberRole(teamId, userId, role, operatorId);
});

ipcMain.handle('team:removeMember', async (event, teamId, userId, operatorId) => {
  return teamService.removeTeamMember(teamId, userId, operatorId);
});

ipcMain.handle('task:getAll', async () => {
  return { success: true, tasks: taskService.getTasks() };
});

ipcMain.handle('task:create', async (event, taskData, operatorId) => {
  return taskService.createTask(taskData, operatorId);
});

ipcMain.handle('task:update', async (event, taskId, updates, operatorId) => {
  return taskService.updateTask(taskId, updates, operatorId);
});

ipcMain.handle('task:updateStatus', async (event, taskId, status, operatorId) => {
  return taskService.updateTaskStatus(taskId, status, operatorId);
});

ipcMain.handle('task:assign', async (event, taskId, assigneeId, operatorId) => {
  return taskService.assignTask(taskId, assigneeId, operatorId);
});

ipcMain.handle('log:getAll', async (event, filters) => {
  const logs = await logService.getLogs(filters);
  return { success: true, logs };
});

ipcMain.handle('log:exportTasks', async (event, teamId, filters) => {
  return exportService.exportTasksReport(teamId, filters);
});

ipcMain.handle('log:exportLogs', async (event, filters) => {
  return exportService.exportLogsReport(filters);
});

ipcMain.handle('app:showDialog', async (event, options) => {
  return dialog.showMessageBox(mainWindow, options);
});
