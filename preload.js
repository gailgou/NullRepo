const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  // 打开图片对话框
  openImageDialog: () => ipcRenderer.invoke('dialog:openImage'),
  
  // 保存图片对话框
  saveImageDialog: (defaultPath) => ipcRenderer.invoke('dialog:saveImage', defaultPath),
  
  // 读取文件
  readFile: (filePath) => ipcRenderer.invoke('file:read', filePath),
  
  // 写入文件
  writeFile: (filePath, base64Data) => ipcRenderer.invoke('file:write', filePath, base64Data)
});
