const isElectron = () => {
  return window.electronAPI !== undefined
}

const createMockAPI = () => {
  const mockData = {
    users: [
      { id: 1, username: 'student1', password: '123456', name: '小明', role: 'student' },
      { id: 2, username: 'student2', password: '123456', name: '小红', role: 'student' },
      { id: 3, username: 'teacher1', password: '123456', name: '张教授', role: 'teacher' },
      { id: 4, username: 'teacher2', password: '123456', name: '李教授', role: 'teacher' }
    ],
    courses: [
      { id: 1, name: '高等数学', teacher_id: 3, teacher_name: '张教授', day_of_week: 1, start_time: '08:00', end_time: '09:40', location: '教学楼A101', capacity: 40, enrolled: 5, is_locked: 0, description: '微积分、线性代数等基础数学知识', remaining: 35 },
      { id: 2, name: '大学物理', teacher_id: 4, teacher_name: '李教授', day_of_week: 2, start_time: '10:00', end_time: '11:40', location: '教学楼B202', capacity: 35, enrolled: 10, is_locked: 0, description: '力学、电磁学、光学等物理基础', remaining: 25 },
      { id: 3, name: '计算机编程', teacher_id: 3, teacher_name: '张教授', day_of_week: 3, start_time: '14:00', end_time: '15:40', location: '计算机实验室C301', capacity: 30, enrolled: 28, is_locked: 0, description: 'Python、JavaScript等编程语言入门', remaining: 2 },
      { id: 4, name: '英语写作', teacher_id: 4, teacher_name: '李教授', day_of_week: 4, start_time: '08:00', end_time: '09:40', location: '教学楼D102', capacity: 25, enrolled: 25, is_locked: 1, description: '学术论文写作与英语表达技巧', remaining: 0 }
    ],
    selections: [],
    period: { id: 1, start_date: '2026-04-01', end_date: '2026-04-30', is_active: 1 }
  }

  let nextUserId = 100

  return {
    login: (username, password, role) => {
      const user = mockData.users.find(u => u.username === username && u.password === password && u.role === role)
      if (user) {
        return { success: true, user: { id: user.id, username: user.username, name: user.name, role: user.role } }
      }
      return { success: false, message: '用户名或密码错误（演示模式）' }
    },

    register: (username, password, name, role) => {
      const exists = mockData.users.find(u => u.username === username)
      if (exists) {
        return { success: false, message: '用户名已存在' }
      }
      const newUser = {
        id: nextUserId++,
        username,
        password,
        name,
        role
      }
      mockData.users.push(newUser)
      return { success: true, user: { id: newUser.id, username: newUser.username, name: newUser.name, role: newUser.role } }
    },

    getAllCourses: () => {
      return { success: true, courses: [...mockData.courses] }
    },

    getCoursesByTeacher: (teacherId) => {
      const courses = mockData.courses.filter(c => c.teacher_id === teacherId)
      return { success: true, courses }
    },

    createCourse: (course) => {
      const newCourse = {
        id: mockData.courses.length + 1,
        ...course,
        enrolled: 0,
        is_locked: 0,
        remaining: course.capacity
      }
      mockData.courses.push(newCourse)
      return { success: true, courseId: newCourse.id }
    },

    updateCourse: (course) => {
      const index = mockData.courses.findIndex(c => c.id === course.id)
      if (index !== -1) {
        mockData.courses[index] = { ...mockData.courses[index], ...course }
        return { success: true }
      }
      return { success: false, message: '课程不存在' }
    },

    deleteCourse: (courseId) => {
      const index = mockData.courses.findIndex(c => c.id === courseId)
      if (index !== -1) {
        mockData.courses.splice(index, 1)
        mockData.selections = mockData.selections.filter(s => s.course_id !== courseId)
        return { success: true }
      }
      return { success: false, message: '课程不存在' }
    },

    checkConflict: (studentId, courseId) => {
      const targetCourse = mockData.courses.find(c => c.id === courseId)
      if (!targetCourse) return { success: true, hasConflict: false }
      
      const studentSelections = mockData.selections.filter(s => s.student_id === studentId)
      for (const sel of studentSelections) {
        const course = mockData.courses.find(c => c.id === sel.course_id)
        if (course && course.day_of_week === targetCourse.day_of_week) {
          const timeOverlap = !(course.end_time <= targetCourse.start_time || targetCourse.end_time <= course.start_time)
          if (timeOverlap) {
            return { success: true, hasConflict: true }
          }
        }
      }
      return { success: true, hasConflict: false }
    },

    getStudentSelections: (studentId) => {
      const selections = mockData.selections.filter(s => s.student_id === studentId)
      const selectionsWithCourse = selections.map(s => {
        const course = mockData.courses.find(c => c.id === s.course_id)
        return {
          ...s,
          course_name: course?.name || '',
          teacher_name: course?.teacher_name || '',
          day_of_week: course?.day_of_week || 0,
          start_time: course?.start_time || '',
          end_time: course?.end_time || '',
          location: course?.location || ''
        }
      })
      return { success: true, selections: selectionsWithCourse }
    },

    selectCourse: (studentId, courseId) => {
      const existing = mockData.selections.find(s => s.student_id === studentId && s.course_id === courseId)
      if (existing) {
        return { success: false, message: '您已选择该课程' }
      }
      
      const course = mockData.courses.find(c => c.id === courseId)
      if (!course) {
        return { success: false, message: '课程不存在' }
      }
      
      if (course.is_locked || course.enrolled >= course.capacity) {
        return { success: false, message: '该课程无法选择' }
      }
      
      mockData.selections.push({
        id: mockData.selections.length + 1,
        student_id: studentId,
        course_id: courseId,
        selected_at: new Date().toISOString()
      })
      
      course.enrolled++
      course.remaining = course.capacity - course.enrolled
      
      if (course.enrolled >= course.capacity) {
        course.is_locked = 1
      }
      
      return { success: true, message: '选课成功' }
    },

    dropCourse: (studentId, courseId) => {
      const index = mockData.selections.findIndex(s => s.student_id === studentId && s.course_id === courseId)
      if (index === -1) {
        return { success: false, message: '您未选择该课程' }
      }
      
      mockData.selections.splice(index, 1)
      
      const course = mockData.courses.find(c => c.id === courseId)
      if (course) {
        course.enrolled--
        course.remaining = course.capacity - course.enrolled
        course.is_locked = 0
      }
      
      return { success: true, message: '退课成功' }
    },

    getCourseSelections: (courseId) => {
      const selections = mockData.selections.filter(s => s.course_id === courseId)
      const selectionsWithStudent = selections.map(s => {
        const user = mockData.users.find(u => u.id === s.student_id)
        return {
          ...s,
          student_name: user?.name || '',
          username: user?.username || ''
        }
      })
      return { success: true, selections: selectionsWithStudent }
    },

    getCurrentPeriod: () => {
      return { success: true, period: mockData.period }
    },

    updatePeriod: (period) => {
      mockData.period = {
        ...mockData.period,
        ...period,
        is_active: 1
      }
      return { success: true }
    }
  }
}

const mockAPI = createMockAPI()

const getAPI = () => {
  if (isElectron()) {
    return window.electronAPI
  }
  console.warn('当前运行在浏览器环境，使用模拟数据')
  return mockAPI
}

export const api = getAPI()
export default api
