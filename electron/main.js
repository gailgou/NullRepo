const { app, BrowserWindow, ipcMain } = require('electron')
const path = require('path')
const Database = require('./database/database')

let mainWindow
let db

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false
    }
  })

  if (process.env.NODE_ENV === 'development') {
    mainWindow.loadURL('http://localhost:3000')
    mainWindow.webContents.openDevTools()
  } else {
    mainWindow.loadFile(path.join(__dirname, '../dist/index.html'))
  }

  mainWindow.on('closed', () => {
    mainWindow = null
  })
}

async function initDatabase() {
  db = new Database()
  await db.init()
  db.insertMockData()
}

app.whenReady().then(async () => {
  await initDatabase()
  createWindow()

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow()
    }
  })
})

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit()
  }
})

ipcMain.handle('user:login', async (event, { username, password, role }) => {
  try {
    const user = db.getUserByUsernameAndPassword(username, password, role)
    if (user) {
      return { success: true, user: { id: user.id, username: user.username, name: user.name, role: user.role } }
    }
    return { success: false, message: '用户名或密码错误' }
  } catch (error) {
    return { success: false, message: error.message }
  }
})

ipcMain.handle('course:getAll', async (event) => {
  try {
    const courses = db.getAllCourses()
    return { success: true, courses }
  } catch (error) {
    return { success: false, message: error.message }
  }
})

ipcMain.handle('course:getByTeacher', async (event, teacherId) => {
  try {
    const courses = db.getCoursesByTeacher(teacherId)
    return { success: true, courses }
  } catch (error) {
    return { success: false, message: error.message }
  }
})

ipcMain.handle('course:create', async (event, course) => {
  try {
    const result = db.createCourse(course)
    return { success: true, courseId: result.lastInsertRowid }
  } catch (error) {
    return { success: false, message: error.message }
  }
})

ipcMain.handle('course:update', async (event, course) => {
  try {
    db.updateCourse(course)
    return { success: true }
  } catch (error) {
    return { success: false, message: error.message }
  }
})

ipcMain.handle('course:delete', async (event, courseId) => {
  try {
    db.deleteCourse(courseId)
    return { success: true }
  } catch (error) {
    return { success: false, message: error.message }
  }
})

ipcMain.handle('selection:getByStudent', async (event, studentId) => {
  try {
    const selections = db.getStudentSelections(studentId)
    return { success: true, selections }
  } catch (error) {
    return { success: false, message: error.message }
  }
})

ipcMain.handle('selection:select', async (event, { studentId, courseId }) => {
  try {
    const result = db.selectCourse(studentId, courseId)
    return result
  } catch (error) {
    return { success: false, message: error.message }
  }
})

ipcMain.handle('selection:drop', async (event, { studentId, courseId }) => {
  try {
    const result = db.dropCourse(studentId, courseId)
    return result
  } catch (error) {
    return { success: false, message: error.message }
  }
})

ipcMain.handle('selection:getByCourse', async (event, courseId) => {
  try {
    const selections = db.getCourseSelections(courseId)
    return { success: true, selections }
  } catch (error) {
    return { success: false, message: error.message }
  }
})

ipcMain.handle('period:get', async (event) => {
  try {
    const period = db.getCurrentPeriod()
    return { success: true, period }
  } catch (error) {
    return { success: false, message: error.message }
  }
})

ipcMain.handle('period:update', async (event, period) => {
  try {
    db.updatePeriod(period)
    return { success: true }
  } catch (error) {
    return { success: false, message: error.message }
  }
})

ipcMain.handle('course:checkConflict', async (event, { studentId, courseId }) => {
  try {
    const hasConflict = db.hasTimeConflict(studentId, courseId)
    return { success: true, hasConflict }
  } catch (error) {
    return { success: false, message: error.message }
  }
})
