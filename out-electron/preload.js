"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
const electron_1 = require("electron");
const electronAPI = {
    store: {
        get: (key) => electron_1.ipcRenderer.invoke('store-get', key),
        set: (key, value) => electron_1.ipcRenderer.invoke('store-set', key, value),
        delete: (key) => electron_1.ipcRenderer.invoke('store-delete', key),
        clear: () => electron_1.ipcRenderer.invoke('store-clear'),
    },
    getScreenSize: () => electron_1.ipcRenderer.invoke('get-screen-size'),
    showReminder: (noteId, title, content) => electron_1.ipcRenderer.send('show-reminder', noteId, title, content),
    closeReminder: (noteId) => electron_1.ipcRenderer.send('close-reminder', noteId),
    minimizeWindow: () => electron_1.ipcRenderer.send('minimize-window'),
    maximizeWindow: () => electron_1.ipcRenderer.send('maximize-window'),
    closeWindow: () => electron_1.ipcRenderer.send('close-window'),
};
electron_1.contextBridge.exposeInMainWorld('electronAPI', electronAPI);
