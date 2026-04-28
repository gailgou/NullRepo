"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
const electron_1 = require("electron");
const path_1 = __importDefault(require("path"));
const child_process_1 = require("child_process");
let mainWindow = null;
let serverProcess = null;
const isDev = process.env.NODE_ENV === 'development';
function createWindow() {
    mainWindow = new electron_1.BrowserWindow({
        width: 1400,
        height: 900,
        webPreferences: {
            nodeIntegration: false,
            contextIsolation: true,
            preload: path_1.default.join(__dirname, 'preload.js')
        },
        title: '兴趣圈',
        icon: path_1.default.join(__dirname, '../../assets/icon.png'),
        backgroundColor: '#f5f5f5'
    });
    if (isDev) {
        mainWindow.loadURL('http://localhost:3000');
        mainWindow.webContents.openDevTools();
    }
    else {
        mainWindow.loadFile(path_1.default.join(__dirname, '../renderer/index.html'));
    }
    mainWindow.on('closed', () => {
        mainWindow = null;
    });
}
function startServer() {
    const serverPath = isDev
        ? path_1.default.join(__dirname, '../server/index.ts')
        : path_1.default.join(__dirname, '../server/index.js');
    if (isDev) {
        serverProcess = (0, child_process_1.fork)('npx', ['ts-node', serverPath], {
            stdio: 'inherit',
            env: { ...process.env, PORT: '3001' }
        });
    }
    else {
        serverProcess = (0, child_process_1.fork)(serverPath, [], {
            stdio: 'inherit',
            env: { ...process.env, PORT: '3001' }
        });
    }
    serverProcess.on('error', (err) => {
        console.error('服务器进程错误:', err);
    });
    serverProcess.on('exit', (code) => {
        console.log(`服务器进程退出，退出码: ${code}`);
    });
}
electron_1.app.whenReady().then(() => {
    startServer();
    setTimeout(() => {
        createWindow();
    }, 2000);
    electron_1.app.on('activate', () => {
        if (electron_1.BrowserWindow.getAllWindows().length === 0) {
            createWindow();
        }
    });
});
electron_1.app.on('window-all-closed', () => {
    if (serverProcess) {
        serverProcess.kill();
    }
    if (process.platform !== 'darwin') {
        electron_1.app.quit();
    }
});
electron_1.app.on('before-quit', () => {
    if (serverProcess) {
        serverProcess.kill();
    }
});
//# sourceMappingURL=main.js.map