const fs = require('fs');
const path = require('path');
const { app } = require('electron');

const DATA_DIR = path.join(app.getPath('userData'), 'data');

function ensureDataDir() {
  if (!fs.existsSync(DATA_DIR)) {
    fs.mkdirSync(DATA_DIR, { recursive: true });
  }
}

function readJsonFile(fileName) {
  ensureDataDir();
  const filePath = path.join(DATA_DIR, fileName);
  
  if (!fs.existsSync(filePath)) {
    return [];
  }
  
  try {
    const content = fs.readFileSync(filePath, 'utf-8');
    return JSON.parse(content);
  } catch (error) {
    console.error(`读取文件 ${fileName} 失败:`, error);
    return [];
  }
}

function writeJsonFile(fileName, data) {
  ensureDataDir();
  const filePath = path.join(DATA_DIR, fileName);
  
  try {
    const content = JSON.stringify(data, null, 2);
    fs.writeFileSync(filePath, content, 'utf-8');
    return true;
  } catch (error) {
    console.error(`写入文件 ${fileName} 失败:`, error);
    return false;
  }
}

function appendToLogFile(data) {
  ensureDataDir();
  const filePath = path.join(DATA_DIR, 'logs.json');
  
  try {
    let logs = [];
    if (fs.existsSync(filePath)) {
      const content = fs.readFileSync(filePath, 'utf-8');
      logs = JSON.parse(content);
    }
    logs.push(data);
    const content = JSON.stringify(logs, null, 2);
    fs.writeFileSync(filePath, content, 'utf-8');
    return true;
  } catch (error) {
    console.error('写入日志文件失败:', error);
    return false;
  }
}

module.exports = {
  readJsonFile,
  writeJsonFile,
  appendToLogFile,
  DATA_DIR,
};
