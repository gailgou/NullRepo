import { app, BrowserWindow } from 'electron';
import path from 'path';
import { fork } from 'child_process';

let mainWindow: BrowserWindow | null = null;
let serverProcess: any = null;

const isDev = process.env.NODE_ENV === 'development';

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    },
    title: '兴趣圈',
    icon: path.join(__dirname, '../../assets/icon.png'),
    backgroundColor: '#f5f5f5'
  });

  if (isDev) {
    mainWindow.loadURL('http://localhost:3000');
    mainWindow.webContents.openDevTools();
  } else {
    mainWindow.loadFile(path.join(__dirname, '../renderer/index.html'));
  }

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

function startServer() {
  const serverPath = isDev 
    ? path.join(__dirname, '../server/index.ts')
    : path.join(__dirname, '../server/index.js');
  
  if (isDev) {
    serverProcess = fork('npx', ['ts-node', serverPath], {
      stdio: 'inherit',
      env: { ...process.env, PORT: '3001' }
    });
  } else {
    serverProcess = fork(serverPath, [], {
      stdio: 'inherit',
      env: { ...process.env, PORT: '3001' }
    });
  }

  serverProcess.on('error', (err: Error) => {
    console.error('服务器进程错误:', err);
  });

  serverProcess.on('exit', (code: number) => {
    console.log(`服务器进程退出，退出码: ${code}`);
  });
}

app.whenReady().then(() => {
  startServer();
  
  setTimeout(() => {
    createWindow();
  }, 2000);

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (serverProcess) {
    serverProcess.kill();
  }
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('before-quit', () => {
  if (serverProcess) {
    serverProcess.kill();
  }
});
