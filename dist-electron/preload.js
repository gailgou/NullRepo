"use strict";
const electron = require("electron");
const electronAPI = {
  captureScreen: () => electron.ipcRenderer.invoke("capture-screen"),
  selectImageFile: () => electron.ipcRenderer.invoke("select-image-file"),
  readFileAsBase64: (filePath) => electron.ipcRenderer.invoke("read-file-as-base64", filePath),
  saveFileDialog: (defaultName) => electron.ipcRenderer.invoke("save-file-dialog", defaultName),
  writeFile: (filePath, content) => electron.ipcRenderer.invoke("write-file", filePath, content),
  getCursorPosition: () => electron.ipcRenderer.invoke("get-cursor-position")
};
electron.contextBridge.exposeInMainWorld("electronAPI", electronAPI);
