const { app, BrowserWindow, ipcMain } = require('electron')
const path = require('path')
const Database = require('./database/database')

let mainWindow
let db
let dbReady = false

function createWindow() {
  console.log('Creating browser window...')
  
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
    console.log('Development mode, loading http://localhost:18765')
    mainWindow.loadURL('http://localhost:18765')
    mainWindow.webContents.openDevTools()
  } else {
    console.log('Production mode, loading dist/index.html')
    mainWindow.loadFile(path.join(__dirname, '../dist/index.html'))
  }

  mainWindow.webContents.on('did-fail-load', (event, errorCode, errorDescription) => {
    console.error('Failed to load:', errorCode, errorDescription)
  })

  mainWindow.webContents.on('did-finish-load', () => {
    console.log('Page finished loading')
  })

  mainWindow.on('closed', () => {
    mainWindow = null
  })
}

async function initDatabase() {
  console.log('Initializing database...')
  try {
    db = new Database()
    await db.init()
    console.log('Database initialized successfully')
    db.insertMockData()
    console.log('Mock data inserted')
    dbReady = true
    return true
  } catch (error) {
    console.error('Database initialization failed:', error)
    return false
  }
}

app.whenReady().then(async () => {
  console.log('App ready, starting initialization...')
  
  const dbSuccess = await initDatabase()
  if (!dbSuccess) {
    console.error('Failed to initialize database, but continuing...')
  }
  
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

function checkDbReady() {
  if (!dbReady || !db) {
    console.error('Database not ready!')
    return false
  }
  return true
}

ipcMain.handle('user:login', async (event, { username, password, role }) => {
  console.log('Login attempt:', { username, role })
  try {
    if (!checkDbReady()) {
      return { success: false, message: '数据库未就绪' }
    }
    const user = db.getUserByUsernameAndPassword(username, password, role)
    if (user) {
      console.log('Login successful:', user.name)
      return { success: true, user: { id: user.id, username: user.username, name: user.name, role: user.role } }
    }
    console.log('Login failed: invalid credentials')
    return { success: false, message: '用户名或密码错误' }
  } catch (error) {
    console.error('Login error:', error)
    return { success: false, message: error.message }
  }
})

ipcMain.handle('user:register', async (event, { username, password, name, role }) => {
  console.log('Register attempt:', { username, name, role })
  try {
    if (!checkDbReady()) {
      return { success: false, message: '数据库未就绪' }
    }
    const result = db.registerUser(username, password, name, role)
    console.log('Register result:', result)
    return result
  } catch (error) {
    console.error('Register error:', error)
    return { success: false, message: error.message }
  }
})

ipcMain.handle('course:getAll', async (event) => {
  console.log('Getting all courses...')
  try {
    if (!checkDbReady()) {
      return { success: false, message: '数据库未就绪', courses: [] }
    }
    const courses = db.getAllCourses()
    console.log(`Found ${courses.length} courses`)
    return { success: true, courses }
  } catch (error) {
    console.error('Get courses error:', error)
    return { success: false, message: error.message, courses: [] }
  }
})

ipcMain.handle('course:getByTeacher', async (event, teacherId) => {
  console.log('Getting courses by teacher:', teacherId)
  try {
    if (!checkDbReady()) {
      return { success: false, message: '数据库未就绪', courses: [] }
    }
    const courses = db.getCoursesByTeacher(teacherId)
    return { success: true, courses }
  } catch (error) {
    console.error('Get courses by teacher error:', error)
    return { success: false, message: error.message, courses: [] }
  }
})

ipcMain.handle('course:create', async (event, course) => {
  console.log('Creating course:', course.name)
  try {
    if (!checkDbReady()) {
      return { success: false, message: '数据库未就绪' }
    }
    const result = db.createCourse(course)
    console.log('Course created, ID:', result.lastInsertRowid)
    return { success: true, courseId: result.lastInsertRowid }
  } catch (error) {
    console.error('Create course error:', error)
    return { success: false, message: error.message }
  }
})

ipcMain.handle('course:update', async (event, course) => {
  console.log('Updating course:', course.id)
  try {
    if (!checkDbReady()) {
      return { success: false, message: '数据库未就绪' }
    }
    db.updateCourse(course)
    return { success: true }
  } catch (error) {
    console.error('Update course error:', error)
    return { success: false, message: error.message }
  }
})

ipcMain.handle('course:delete', async (event, courseId) => {
  console.log('Deleting course:', courseId)
  try {
    if (!checkDbReady()) {
      return { success: false, message: '数据库未就绪' }
    }
    db.deleteCourse(courseId)
    return { success: true }
  } catch (error) {
    console.error('Delete course error:', error)
    return { success: false, message: error.message }
  }
})

ipcMain.handle('selection:getByStudent', async (event, studentId) => {
  console.log('Getting selections for student:', studentId)
  try {
    if (!checkDbReady()) {
      return { success: false, message: '数据库未就绪', selections: [] }
    }
    const selections = db.getStudentSelections(studentId)
    return { success: true, selections }
  } catch (error) {
    console.error('Get selections error:', error)
    return { success: false, message: error.message, selections: [] }
  }
})

ipcMain.handle('selection:select', async (event, { studentId, courseId }) => {
  console.log('Student', studentId, 'selecting course', courseId)
  try {
    if (!checkDbReady()) {
      return { success: false, message: '数据库未就绪' }
    }
    const result = db.selectCourse(studentId, courseId)
    console.log('Select result:', result)
    return result
  } catch (error) {
    console.error('Select course error:', error)
    return { success: false, message: error.message }
  }
})

ipcMain.handle('selection:drop', async (event, { studentId, courseId }) => {
  console.log('Student', studentId, 'dropping course', courseId)
  try {
    if (!checkDbReady()) {
      return { success: false, message: '数据库未就绪' }
    }
    const result = db.dropCourse(studentId, courseId)
    return result
  } catch (error) {
    console.error('Drop course error:', error)
    return { success: false, message: error.message }
  }
})

ipcMain.handle('selection:getByCourse', async (event, courseId) => {
  console.log('Getting selections for course:', courseId)
  try {
    if (!checkDbReady()) {
      return { success: false, message: '数据库未就绪', selections: [] }
    }
    const selections = db.getCourseSelections(courseId)
    return { success: true, selections }
  } catch (error) {
    console.error('Get course selections error:', error)
    return { success: false, message: error.message, selections: [] }
  }
})

ipcMain.handle('period:get', async (event) => {
  console.log('Getting current period...')
  try {
    if (!checkDbReady()) {
      return { success: false, message: '数据库未就绪', period: null }
    }
    const period = db.getCurrentPeriod()
    console.log('Current period:', period)
    return { success: true, period }
  } catch (error) {
    console.error('Get period error:', error)
    return { success: false, message: error.message, period: null }
  }
})

ipcMain.handle('period:update', async (event, period) => {
  console.log('Updating period:', period)
  try {
    if (!checkDbReady()) {
      return { success: false, message: '数据库未就绪' }
    }
    db.updatePeriod(period)
    return { success: true }
  } catch (error) {
    console.error('Update period error:', error)
    return { success: false, message: error.message }
  }
})

ipcMain.handle('course:checkConflict', async (event, { studentId, courseId }) => {
  console.log('Checking conflict for student', studentId, 'course', courseId)
  try {
    if (!checkDbReady()) {
      return { success: false, message: '数据库未就绪', hasConflict: false }
    }
    const hasConflict = db.hasTimeConflict(studentId, courseId)
    console.log('Conflict check result:', hasConflict)
    return { success: true, hasConflict }
  } catch (error) {
    console.error('Check conflict error:', error)
    return { success: false, message: error.message, hasConflict: false }
  }
})
