const { contextBridge, ipcRenderer } = require('electron')

contextBridge.exposeInMainWorld('electronAPI', {
  // 用户相关
  login: (username, password, role) => 
    ipcRenderer.invoke('user:login', { username, password, role }),
  
  register: (username, password, name, role) =>
    ipcRenderer.invoke('user:register', { username, password, name, role }),

  // 课程相关
  getAllCourses: () => ipcRenderer.invoke('course:getAll'),
  getCoursesByTeacher: (teacherId) => ipcRenderer.invoke('course:getByTeacher', teacherId),
  createCourse: (course) => ipcRenderer.invoke('course:create', course),
  updateCourse: (course) => ipcRenderer.invoke('course:update', course),
  deleteCourse: (courseId) => ipcRenderer.invoke('course:delete', courseId),
  checkConflict: (studentId, courseId) => 
    ipcRenderer.invoke('course:checkConflict', { studentId, courseId }),

  // 选课相关
  getStudentSelections: (studentId) => ipcRenderer.invoke('selection:getByStudent', studentId),
  selectCourse: (studentId, courseId) => 
    ipcRenderer.invoke('selection:select', { studentId, courseId }),
  dropCourse: (studentId, courseId) => 
    ipcRenderer.invoke('selection:drop', { studentId, courseId }),
  getCourseSelections: (courseId) => ipcRenderer.invoke('selection:getByCourse', courseId),

  // 选课周期相关
  getCurrentPeriod: () => ipcRenderer.invoke('period:get'),
  updatePeriod: (period) => ipcRenderer.invoke('period:update', period)
})
