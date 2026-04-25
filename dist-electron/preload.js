"use strict";
const electron = require("electron");
const electronAPI = {
  startPicking: () => electron.ipcRenderer.invoke("start-picking"),
  stopPicking: () => electron.ipcRenderer.invoke("stop-picking"),
  confirmColor: (colorData) => electron.ipcRenderer.invoke("confirm-color", colorData),
  captureAndGetColor: () => electron.ipcRenderer.invoke("capture-and-get-color"),
  getScreenshots: () => electron.ipcRenderer.invoke("get-screenshots"),
  onScreenshotsUpdated: (callback) => {
    electron.ipcRenderer.on("screenshots-updated", (_, screenshots) => callback(screenshots));
  },
  onColorConfirmed: (callback) => {
    electron.ipcRenderer.on("color-confirmed", (_, colorData) => callback(colorData));
  },
  captureScreen: () => electron.ipcRenderer.invoke("capture-screen"),
  selectImageFile: () => electron.ipcRenderer.invoke("select-image-file"),
  readFileAsBase64: (filePath) => electron.ipcRenderer.invoke("read-file-as-base64", filePath),
  saveFileDialog: (defaultName) => electron.ipcRenderer.invoke("save-file-dialog", defaultName),
  writeFile: (filePath, content) => electron.ipcRenderer.invoke("write-file", filePath, content),
  getCursorPosition: () => electron.ipcRenderer.invoke("get-cursor-position")
};
electron.contextBridge.exposeInMainWorld("electronAPI", electronAPI);
