import { contextBridge, ipcRenderer } from 'electron'

const electronAPI = {
  captureScreen: () => ipcRenderer.invoke('capture-screen'),
  selectImageFile: () => ipcRenderer.invoke('select-image-file'),
  readFileAsBase64: (filePath: string) => ipcRenderer.invoke('read-file-as-base64', filePath),
  saveFileDialog: (defaultName: string) => ipcRenderer.invoke('save-file-dialog', defaultName),
  writeFile: (filePath: string, content: string) => ipcRenderer.invoke('write-file', filePath, content),
  getCursorPosition: () => ipcRenderer.invoke('get-cursor-position')
}

contextBridge.exposeInMainWorld('electronAPI', electronAPI)

export type ElectronAPI = typeof electronAPI
