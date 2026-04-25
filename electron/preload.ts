import { contextBridge, ipcRenderer } from 'electron'

const electronAPI = {
  startPicking: () => ipcRenderer.invoke('start-picking'),
  stopPicking: () => ipcRenderer.invoke('stop-picking'),
  confirmColor: (colorData: any) => ipcRenderer.invoke('confirm-color', colorData),
  captureAndGetColor: () => ipcRenderer.invoke('capture-and-get-color'),
  getScreenshots: () => ipcRenderer.invoke('get-screenshots'),
  onScreenshotsUpdated: (callback: (screenshots: any[]) => void) => {
    ipcRenderer.on('screenshots-updated', (_, screenshots) => callback(screenshots))
  },
  onColorConfirmed: (callback: (colorData: any) => void) => {
    ipcRenderer.on('color-confirmed', (_, colorData) => callback(colorData))
  },
  
  captureScreen: () => ipcRenderer.invoke('capture-screen'),
  selectImageFile: () => ipcRenderer.invoke('select-image-file'),
  readFileAsBase64: (filePath: string) => ipcRenderer.invoke('read-file-as-base64', filePath),
  saveFileDialog: (defaultName: string) => ipcRenderer.invoke('save-file-dialog', defaultName),
  writeFile: (filePath: string, content: string) => ipcRenderer.invoke('write-file', filePath, content),
  getCursorPosition: () => ipcRenderer.invoke('get-cursor-position')
}

contextBridge.exposeInMainWorld('electronAPI', electronAPI)

export type ElectronAPI = typeof electronAPI
