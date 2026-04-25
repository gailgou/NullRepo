"use strict";
const electron = require("electron");
const path = require("path");
const fs = require("fs");
function _interopNamespaceDefault(e) {
  const n = Object.create(null, { [Symbol.toStringTag]: { value: "Module" } });
  if (e) {
    for (const k in e) {
      if (k !== "default") {
        const d = Object.getOwnPropertyDescriptor(e, k);
        Object.defineProperty(n, k, d.get ? d : {
          enumerable: true,
          get: () => e[k]
        });
      }
    }
  }
  n.default = e;
  return Object.freeze(n);
}
const fs__namespace = /* @__PURE__ */ _interopNamespaceDefault(fs);
let mainWindow = null;
function createMainWindow() {
  mainWindow = new electron.BrowserWindow({
    width: 900,
    height: 700,
    minWidth: 800,
    minHeight: 600,
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      nodeIntegration: false,
      contextIsolation: true
    },
    titleBarStyle: "hiddenInset",
    vibrancy: "under-window"
  });
  if (process.env.VITE_DEV_SERVER_URL) {
    mainWindow.loadURL(process.env.VITE_DEV_SERVER_URL);
    mainWindow.webContents.openDevTools();
  } else {
    mainWindow.loadFile(path.join(__dirname, "../dist/index.html"));
  }
  mainWindow.on("closed", () => {
    mainWindow = null;
  });
}
electron.app.whenReady().then(() => {
  createMainWindow();
  electron.app.on("activate", () => {
    if (electron.BrowserWindow.getAllWindows().length === 0) {
      createMainWindow();
    }
  });
});
electron.app.on("window-all-closed", () => {
  if (process.platform !== "darwin") {
    electron.app.quit();
  }
});
electron.ipcMain.handle("capture-screen", async () => {
  const displays = electron.screen.getAllDisplays();
  for (let i = 0; i < displays.length; i++) {
  }
  const sources = await electron.desktopCapturer.getSources({
    types: ["screen"],
    thumbnailSize: {
      width: 3840,
      height: 2160
    }
  });
  if (sources.length > 0) {
    const captures = [];
    for (let i = 0; i < Math.min(sources.length, displays.length); i++) {
      const source = sources[i];
      if (source.thumbnail) {
        const imageData = source.thumbnail.toDataURL();
        captures.push({
          displayId: i,
          imageData
        });
      }
    }
    return captures;
  }
  return [];
});
electron.ipcMain.handle("select-image-file", async () => {
  if (!mainWindow) return null;
  const result = await electron.dialog.showOpenDialog(mainWindow, {
    properties: ["openFile"],
    filters: [
      { name: "Images", extensions: ["jpg", "jpeg", "png", "gif", "webp", "bmp"] }
    ]
  });
  if (!result.canceled && result.filePaths.length > 0) {
    const filePath = result.filePaths[0];
    return filePath;
  }
  return null;
});
electron.ipcMain.handle("read-file-as-base64", async (_, filePath) => {
  var _a;
  try {
    const buffer = fs__namespace.readFileSync(filePath);
    const base64 = buffer.toString("base64");
    const ext = ((_a = filePath.split(".").pop()) == null ? void 0 : _a.toLowerCase()) || "png";
    const mimeTypes = {
      "jpg": "image/jpeg",
      "jpeg": "image/jpeg",
      "png": "image/png",
      "gif": "image/gif",
      "webp": "image/webp",
      "bmp": "image/bmp"
    };
    const mimeType = mimeTypes[ext] || "image/png";
    return `data:${mimeType};base64,${base64}`;
  } catch (error) {
    return null;
  }
});
electron.ipcMain.handle("save-file-dialog", async (_, defaultName) => {
  if (!mainWindow) return null;
  const result = await electron.dialog.showSaveDialog(mainWindow, {
    defaultPath: defaultName,
    filters: [
      { name: "JSON", extensions: ["json"] },
      { name: "CSS", extensions: ["css"] },
      { name: "All Files", extensions: ["*"] }
    ]
  });
  if (!result.canceled && result.filePath) {
    return result.filePath;
  }
  return null;
});
electron.ipcMain.handle("write-file", async (_, filePath, content) => {
  try {
    fs__namespace.writeFileSync(filePath, content, "utf-8");
    return { success: true };
  } catch (error) {
    return { success: false, error: error.message };
  }
});
electron.ipcMain.handle("get-cursor-position", async () => {
  return electron.screen.getCursorScreenPoint();
});
