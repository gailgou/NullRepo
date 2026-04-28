const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  getBackendUrl: () => ipcRenderer.invoke('get-backend-url'),
  onBackendReady: (callback) => ipcRenderer.on('backend-ready', callback),
  removeAllListeners: (channel) => ipcRenderer.removeAllListeners(channel)
});
