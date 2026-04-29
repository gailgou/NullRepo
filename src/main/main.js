const { app, BrowserWindow, ipcMain, dialog } = require('electron')
const path = require('path')
const fs = require('fs')

app.disableHardwareAcceleration()
app.commandLine.appendSwitch('disable-gpu')
app.commandLine.appendSwitch('disable-gpu-sandbox')
app.commandLine.appendSwitch('no-sandbox')

let mainWindow
let dataStore = {
  strategies: [],
  scoreRanges: [],
  positionRecords: [],
  rebalanceHistory: [],
  config: {}
}

let dataFilePath = ''

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: false
    }
  })

  if (process.env.NODE_ENV === 'development') {
    mainWindow.loadURL('http://localhost:5180')
    mainWindow.webContents.openDevTools()
  } else {
    mainWindow.loadFile(path.join(__dirname, '../../dist/index.html'))
  }
}

function initDataStore() {
  try {
    const projectPath = path.join(__dirname, '..', '..', '..')
    dataFilePath = path.join(projectPath, 'portfolio-data.json')
  } catch (error) {
    const userDataPath = app.getPath('userData')
    dataFilePath = path.join(userDataPath, 'portfolio-data.json')
  }
  
  if (fs.existsSync(dataFilePath)) {
    try {
      const data = fs.readFileSync(dataFilePath, 'utf8')
      dataStore = JSON.parse(data)
    } catch (error) {
      console.error('加载数据文件失败:', error)
      initDefaultData()
    }
  } else {
    initDefaultData()
  }
}

function initDefaultData() {
  dataStore = {
    strategies: [
      {
        id: 1,
        name: '默认策略',
        description: '系统默认仓位配比策略',
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString()
      }
    ],
    scoreRanges: [
      {
        id: 1,
        strategy_id: 1,
        min_score: 0,
        max_score: 30,
        dividend_ratio: 0.1,
        broad_market_ratio: 0.1,
        satellite_ratio: 0,
        cash_ratio: 0.8,
        created_at: new Date().toISOString()
      },
      {
        id: 2,
        strategy_id: 1,
        min_score: 30,
        max_score: 50,
        dividend_ratio: 0.2,
        broad_market_ratio: 0.2,
        satellite_ratio: 0.1,
        cash_ratio: 0.5,
        created_at: new Date().toISOString()
      },
      {
        id: 3,
        strategy_id: 1,
        min_score: 50,
        max_score: 70,
        dividend_ratio: 0.3,
        broad_market_ratio: 0.3,
        satellite_ratio: 0.2,
        cash_ratio: 0.2,
        created_at: new Date().toISOString()
      },
      {
        id: 4,
        strategy_id: 1,
        min_score: 70,
        max_score: 100,
        dividend_ratio: 0.35,
        broad_market_ratio: 0.35,
        satellite_ratio: 0.25,
        cash_ratio: 0.05,
        created_at: new Date().toISOString()
      }
    ],
    positionRecords: [],
    rebalanceHistory: [],
    config: {
      rebalanceThreshold: 20
    }
  }
}

function saveDataStore() {
  try {
    fs.writeFileSync(dataFilePath, JSON.stringify(dataStore, null, 2), 'utf8')
  } catch (error) {
    console.error('保存数据文件失败:', error)
  }
}

function getNextId(array) {
  if (array.length === 0) return 1
  return Math.max(...array.map(item => item.id)) + 1
}

app.whenReady().then(() => {
  initDataStore()
  createWindow()
  
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow()
    }
  })
})

app.on('window-all-closed', () => {
  saveDataStore()
  if (process.platform !== 'darwin') {
    app.quit()
  }
})

// 策略管理API
ipcMain.handle('get-strategies', () => {
  return [...dataStore.strategies].sort((a, b) => new Date(b.updated_at) - new Date(a.updated_at))
})

ipcMain.handle('get-strategy', (event, id) => {
  return dataStore.strategies.find(s => s.id === id) || null
})

ipcMain.handle('create-strategy', (event, name, description) => {
  const newStrategy = {
    id: getNextId(dataStore.strategies),
    name,
    description: description || '',
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString()
  }
  dataStore.strategies.push(newStrategy)
  saveDataStore()
  return newStrategy.id
})

ipcMain.handle('update-strategy', (event, id, name, description) => {
  const index = dataStore.strategies.findIndex(s => s.id === id)
  if (index !== -1) {
    dataStore.strategies[index] = {
      ...dataStore.strategies[index],
      name,
      description: description || '',
      updated_at: new Date().toISOString()
    }
    saveDataStore()
  }
  return true
})

ipcMain.handle('delete-strategy', (event, id) => {
  dataStore.strategies = dataStore.strategies.filter(s => s.id !== id)
  dataStore.scoreRanges = dataStore.scoreRanges.filter(r => r.strategy_id !== id)
  dataStore.positionRecords = dataStore.positionRecords.filter(r => r.strategy_id !== id)
  dataStore.rebalanceHistory = dataStore.rebalanceHistory.filter(r => r.strategy_id !== id)
  saveDataStore()
  return true
})

// 评分区间API
ipcMain.handle('get-score-ranges', (event, strategyId) => {
  return [...dataStore.scoreRanges]
    .filter(r => r.strategy_id === strategyId)
    .sort((a, b) => a.min_score - b.min_score)
})

ipcMain.handle('save-score-ranges', (event, strategyId, ranges) => {
  dataStore.scoreRanges = dataStore.scoreRanges.filter(r => r.strategy_id !== strategyId)
  
  for (const range of ranges) {
    dataStore.scoreRanges.push({
      id: getNextId(dataStore.scoreRanges),
      strategy_id: strategyId,
      min_score: range.minScore,
      max_score: range.maxScore,
      dividend_ratio: range.dividendRatio,
      broad_market_ratio: range.broadMarketRatio,
      satellite_ratio: range.satelliteRatio,
      cash_ratio: range.cashRatio,
      created_at: new Date().toISOString()
    })
  }
  
  saveDataStore()
  return true
})

// 仓位记录API
ipcMain.handle('create-position-record', (event, record) => {
  const newRecord = {
    id: getNextId(dataStore.positionRecords),
    strategy_id: record.strategyId,
    total_capital: record.totalCapital,
    market_score: record.marketScore,
    dividend_amount: record.dividendAmount,
    broad_market_amount: record.broadMarketAmount,
    satellite_amount: record.satelliteAmount,
    cash_amount: record.cashAmount,
    dividend_ratio: record.dividendRatio,
    broad_market_ratio: record.broadMarketRatio,
    satellite_ratio: record.satelliteRatio,
    cash_ratio: record.cashRatio,
    record_date: record.recordDate,
    created_at: new Date().toISOString()
  }
  dataStore.positionRecords.push(newRecord)
  saveDataStore()
  return newRecord.id
})

ipcMain.handle('get-position-records', (event, strategyId, limit = 30) => {
  return [...dataStore.positionRecords]
    .filter(r => r.strategy_id === strategyId)
    .sort((a, b) => new Date(b.record_date) - new Date(a.record_date))
    .slice(0, limit)
})

// 调仓历史API
ipcMain.handle('create-rebalance-record', (event, record) => {
  const newRecord = {
    id: getNextId(dataStore.rebalanceHistory),
    strategy_id: record.strategyId,
    previous_total_capital: record.previousTotalCapital,
    new_total_capital: record.newTotalCapital,
    previous_score: record.previousScore,
    new_score: record.newScore,
    score_difference: record.scoreDifference,
    rebalance_threshold: record.rebalanceThreshold,
    needs_rebalance: record.needsRebalance ? 1 : 0,
    previous_dividend_amount: record.previousDividendAmount,
    previous_broad_market_amount: record.previousBroadMarketAmount,
    previous_satellite_amount: record.previousSatelliteAmount,
    previous_cash_amount: record.previousCashAmount,
    new_dividend_amount: record.newDividendAmount,
    new_broad_market_amount: record.newBroadMarketAmount,
    new_satellite_amount: record.newSatelliteAmount,
    new_cash_amount: record.newCashAmount,
    created_at: new Date().toISOString()
  }
  dataStore.rebalanceHistory.push(newRecord)
  saveDataStore()
  return newRecord.id
})

ipcMain.handle('get-rebalance-history', (event, strategyId, limit = 30) => {
  return [...dataStore.rebalanceHistory]
    .filter(r => r.strategy_id === strategyId)
    .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
    .slice(0, limit)
})

// 获取上月仓位记录
ipcMain.handle('get-last-month-position', (event, strategyId) => {
  const records = [...dataStore.positionRecords]
    .filter(r => r.strategy_id === strategyId)
    .sort((a, b) => new Date(b.record_date) - new Date(a.record_date))
  return records[0] || null
})

// 系统配置API
ipcMain.handle('get-config', (event, key) => {
  return dataStore.config[key] || null
})

ipcMain.handle('save-config', (event, key, value) => {
  dataStore.config[key] = value
  saveDataStore()
  return true
})

// 数据库路径配置（用于同步）
ipcMain.handle('select-db-path', async () => {
  const result = await dialog.showOpenDialog(mainWindow, {
    title: '选择数据文件位置',
    buttonLabel: '选择',
    properties: ['openFile', 'createDirectory'],
    filters: [
      { name: '数据文件', extensions: ['json'] },
      { name: '所有文件', extensions: ['*'] }
    ]
  })
  
  if (result.canceled) {
    return null
  }
  
  const selectedPath = result.filePaths[0]
  
  try {
    if (fs.existsSync(selectedPath)) {
      const data = fs.readFileSync(selectedPath, 'utf8')
      const parsedData = JSON.parse(data)
      dataStore = parsedData
      dataFilePath = selectedPath
      saveDataStore()
    }
  } catch (error) {
    console.error('加载数据文件失败:', error)
  }
  
  return selectedPath
})

ipcMain.handle('get-current-db-path', () => {
  return dataFilePath
})
