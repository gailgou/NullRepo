const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  loadSettings: () => ipcRenderer.invoke('load-settings'),
  saveSettings: (settings) => ipcRenderer.invoke('save-settings', settings),
  loadStats: () => ipcRenderer.invoke('load-stats'),
  saveStats: (stats) => ipcRenderer.invoke('save-stats', stats),
  completeTomato: () => ipcRenderer.invoke('complete-tomato'),
  hideWindow: () => ipcRenderer.invoke('window-hide'),
  showWindow: () => ipcRenderer.invoke('window-show'),
  minimizeWindow: () => ipcRenderer.invoke('window-minimize')
});
