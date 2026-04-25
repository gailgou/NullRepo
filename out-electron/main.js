"use strict";
var __createBinding = (this && this.__createBinding) || (Object.create ? (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    var desc = Object.getOwnPropertyDescriptor(m, k);
    if (!desc || ("get" in desc ? !m.__esModule : desc.writable || desc.configurable)) {
      desc = { enumerable: true, get: function() { return m[k]; } };
    }
    Object.defineProperty(o, k2, desc);
}) : (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    o[k2] = m[k];
}));
var __setModuleDefault = (this && this.__setModuleDefault) || (Object.create ? (function(o, v) {
    Object.defineProperty(o, "default", { enumerable: true, value: v });
}) : function(o, v) {
    o["default"] = v;
});
var __importStar = (this && this.__importStar) || (function () {
    var ownKeys = function(o) {
        ownKeys = Object.getOwnPropertyNames || function (o) {
            var ar = [];
            for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) ar[ar.length] = k;
            return ar;
        };
        return ownKeys(o);
    };
    return function (mod) {
        if (mod && mod.__esModule) return mod;
        var result = {};
        if (mod != null) for (var k = ownKeys(mod), i = 0; i < k.length; i++) if (k[i] !== "default") __createBinding(result, mod, k[i]);
        __setModuleDefault(result, mod);
        return result;
    };
})();
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
const electron_1 = require("electron");
const path = __importStar(require("path"));
const electron_store_1 = __importDefault(require("electron-store"));
const store = new electron_store_1.default();
let mainWindow = null;
let reminderWindows = new Map();
const isDev = process.env.NODE_ENV === 'development' || !electron_1.app.isPackaged;
function getViteDevUrl() {
    return 'http://localhost:5175';
}
function getFilePath(relativePath) {
    if (isDev) {
        return path.join(process.cwd(), relativePath);
    }
    return path.join(__dirname, relativePath);
}
function createMainWindow() {
    const { width, height } = electron_1.screen.getPrimaryDisplay().workAreaSize;
    mainWindow = new electron_1.BrowserWindow({
        width: 1000,
        height: 700,
        x: Math.floor(width / 2 - 500),
        y: Math.floor(height / 2 - 350),
        frame: false,
        transparent: false,
        backgroundColor: '#f5f5f5',
        webPreferences: {
            nodeIntegration: false,
            contextIsolation: true,
            preload: path.join(__dirname, 'preload.js'),
            devTools: true,
        },
        alwaysOnTop: false,
        resizable: true,
        minWidth: 800,
        minHeight: 500,
        skipTaskbar: false,
        titleBarStyle: 'hidden',
    });
    if (isDev) {
        console.log('🚀 开发模式，加载 Vite 服务器:', getViteDevUrl());
        mainWindow.loadURL(getViteDevUrl());
        mainWindow.webContents.openDevTools({ mode: 'detach' });
    }
    else {
        const indexPath = path.join(__dirname, '../dist/index.html');
        console.log('📦 生产模式，加载文件:', indexPath);
        mainWindow.loadFile(indexPath);
    }
    mainWindow.on('closed', () => {
        mainWindow = null;
    });
    mainWindow.webContents.on('did-fail-load', (event, errorCode, errorDescription) => {
        console.error('❌ 页面加载失败:', errorCode, errorDescription);
        if (isDev) {
            setTimeout(() => {
                mainWindow?.reload();
            }, 2000);
        }
    });
}
function createReminderWindow(noteId, title, content) {
    const { width, height } = electron_1.screen.getPrimaryDisplay().workAreaSize;
    const reminderWindow = new electron_1.BrowserWindow({
        width: 400,
        height: 200,
        x: width - 420,
        y: height - 240,
        frame: true,
        transparent: false,
        webPreferences: {
            nodeIntegration: false,
            contextIsolation: true,
        },
        alwaysOnTop: true,
        resizable: false,
    });
    if (isDev) {
        reminderWindow.loadURL(getViteDevUrl() + '/reminder.html');
    }
    else {
        reminderWindow.loadFile(path.join(__dirname, '../dist/reminder.html'));
    }
    reminderWindow.once('ready-to-show', () => {
        reminderWindow.show();
        reminderWindow.webContents.send('reminder-data', { noteId, title, content });
    });
    reminderWindows.set(noteId, reminderWindow);
    reminderWindow.on('closed', () => {
        reminderWindows.delete(noteId);
    });
}
electron_1.app.whenReady().then(() => {
    console.log('✅ Electron 应用已启动');
    console.log('📍 当前目录:', __dirname);
    console.log('🔧 开发模式:', isDev);
    createMainWindow();
    electron_1.app.on('activate', () => {
        if (electron_1.BrowserWindow.getAllWindows().length === 0) {
            createMainWindow();
        }
    });
});
electron_1.app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') {
        electron_1.app.quit();
    }
});
electron_1.ipcMain.handle('store-get', async (_, key) => {
    return store.get(key);
});
electron_1.ipcMain.handle('store-set', async (_, key, value) => {
    return store.set(key, value);
});
electron_1.ipcMain.handle('store-delete', async (_, key) => {
    return store.delete(key);
});
electron_1.ipcMain.handle('store-clear', async () => {
    return store.clear();
});
electron_1.ipcMain.handle('get-screen-size', async () => {
    const { width, height } = electron_1.screen.getPrimaryDisplay().workAreaSize;
    return { width, height };
});
electron_1.ipcMain.on('show-reminder', async (_, noteId, title, content) => {
    createReminderWindow(noteId, title, content);
    if (electron_1.Notification.isSupported()) {
        const notification = new electron_1.Notification({
            title: `便签提醒: ${title}`,
            body: content.substring(0, 100),
        });
        notification.show();
    }
});
electron_1.ipcMain.on('close-reminder', (_, noteId) => {
    const window = reminderWindows.get(noteId);
    if (window) {
        window.close();
    }
});
electron_1.ipcMain.on('minimize-window', () => {
    mainWindow?.minimize();
});
electron_1.ipcMain.on('maximize-window', () => {
    if (mainWindow?.isMaximized()) {
        mainWindow.unmaximize();
    }
    else {
        mainWindow?.maximize();
    }
});
electron_1.ipcMain.on('close-window', () => {
    mainWindow?.close();
});
