const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  userLogin: (username, password) => ipcRenderer.invoke('user:login', username, password),
  userRegister: (username, password, displayName) => ipcRenderer.invoke('user:register', username, password, displayName),
  getAllUsers: () => ipcRenderer.invoke('user:getAll'),
  getUserById: (userId) => ipcRenderer.invoke('user:getById', userId),

  getTeams: () => ipcRenderer.invoke('team:getAll'),
  createTeam: (name, description, ownerId) => ipcRenderer.invoke('team:create', name, description, ownerId),
  addTeamMember: (teamId, userId, role, operatorId) => ipcRenderer.invoke('team:addMember', teamId, userId, role, operatorId),
  updateMemberRole: (teamId, userId, role, operatorId) => ipcRenderer.invoke('team:updateMemberRole', teamId, userId, role, operatorId),
  removeTeamMember: (teamId, userId, operatorId) => ipcRenderer.invoke('team:removeMember', teamId, userId, operatorId),

  getTasks: () => ipcRenderer.invoke('task:getAll'),
  createTask: (taskData, operatorId) => ipcRenderer.invoke('task:create', taskData, operatorId),
  updateTask: (taskId, updates, operatorId) => ipcRenderer.invoke('task:update', taskId, updates, operatorId),
  updateTaskStatus: (taskId, status, operatorId) => ipcRenderer.invoke('task:updateStatus', taskId, status, operatorId),
  assignTask: (taskId, assigneeId, operatorId) => ipcRenderer.invoke('task:assign', taskId, assigneeId, operatorId),

  getLogs: (filters) => ipcRenderer.invoke('log:getAll', filters),
  exportTasksReport: (teamId, filters) => ipcRenderer.invoke('log:exportTasks', teamId, filters),
  exportLogsReport: (filters) => ipcRenderer.invoke('log:exportLogs', filters),

  showDialog: (options) => ipcRenderer.invoke('app:showDialog', options),
});
