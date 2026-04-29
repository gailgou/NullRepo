const { contextBridge, ipcRenderer } = require('electron')

contextBridge.exposeInMainWorld('electronAPI', {
  // 策略管理
  getStrategies: () => ipcRenderer.invoke('get-strategies'),
  getStrategy: (id) => ipcRenderer.invoke('get-strategy', id),
  createStrategy: (name, description) => ipcRenderer.invoke('create-strategy', name, description),
  updateStrategy: (id, name, description) => ipcRenderer.invoke('update-strategy', id, name, description),
  deleteStrategy: (id) => ipcRenderer.invoke('delete-strategy', id),
  
  // 评分区间
  getScoreRanges: (strategyId) => ipcRenderer.invoke('get-score-ranges', strategyId),
  saveScoreRanges: (strategyId, ranges) => ipcRenderer.invoke('save-score-ranges', strategyId, ranges),
  
  // 仓位记录
  createPositionRecord: (record) => ipcRenderer.invoke('create-position-record', record),
  getPositionRecords: (strategyId, limit) => ipcRenderer.invoke('get-position-records', strategyId, limit),
  
  // 调仓历史
  createRebalanceRecord: (record) => ipcRenderer.invoke('create-rebalance-record', record),
  getRebalanceHistory: (strategyId, limit) => ipcRenderer.invoke('get-rebalance-history', strategyId, limit),
  
  // 获取上月仓位
  getLastMonthPosition: (strategyId) => ipcRenderer.invoke('get-last-month-position', strategyId),
  
  // 系统配置
  getConfig: (key) => ipcRenderer.invoke('get-config', key),
  saveConfig: (key, value) => ipcRenderer.invoke('save-config', key, value),
  
  // 数据库路径配置
  selectDbPath: () => ipcRenderer.invoke('select-db-path'),
  getCurrentDbPath: () => ipcRenderer.invoke('get-current-db-path')
})
