const initSqlJs = require('sql.js')
const path = require('path')
const fs = require('fs')

class CourseDatabase {
  constructor() {
    this.dbPath = path.join(__dirname, '../../data')
    this.dbFile = path.join(this.dbPath, 'course.db')
    this.db = null
  }

  async init() {
    if (!fs.existsSync(this.dbPath)) {
      fs.mkdirSync(this.dbPath, { recursive: true })
    }

    const SQL = await initSqlJs()
    
    if (fs.existsSync(this.dbFile)) {
      const fileBuffer = fs.readFileSync(this.dbFile)
      this.db = new SQL.Database(fileBuffer)
    } else {
      this.db = new SQL.Database()
    }

    this.createTables()
  }

  createTables() {
    this.db.run(`
      CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        name TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('student', 'teacher'))
      )
    `)

    this.db.run(`
      CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        teacher_id INTEGER NOT NULL,
        teacher_name TEXT NOT NULL,
        day_of_week INTEGER NOT NULL CHECK(day_of_week BETWEEN 1 AND 7),
        start_time TEXT NOT NULL,
        end_time TEXT NOT NULL,
        location TEXT NOT NULL,
        capacity INTEGER NOT NULL DEFAULT 30,
        enrolled INTEGER NOT NULL DEFAULT 0,
        is_locked INTEGER NOT NULL DEFAULT 0,
        description TEXT,
        FOREIGN KEY (teacher_id) REFERENCES users(id)
      )
    `)

    this.db.run(`
      CREATE TABLE IF NOT EXISTS selections (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        course_id INTEGER NOT NULL,
        selected_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (student_id) REFERENCES users(id),
        FOREIGN KEY (course_id) REFERENCES courses(id),
        UNIQUE(student_id, course_id)
      )
    `)

    this.db.run(`
      CREATE TABLE IF NOT EXISTS selection_periods (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        start_date DATE NOT NULL,
        end_date DATE NOT NULL,
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
      )
    `)

    this.saveDatabase()
  }

  saveDatabase() {
    const data = this.db.export()
    const buffer = Buffer.from(data)
    fs.writeFileSync(this.dbFile, buffer)
  }

  prepare(sql) {
    const self = this
    return {
      run: (...params) => {
        self.db.run(sql, params)
        self.saveDatabase()
        const result = self.db.exec('SELECT last_insert_rowid() as id')
        const lastId = result && result[0] && result[0].values && result[0].values[0] ? result[0].values[0][0] : undefined
        return { lastInsertRowid: lastId, changes: self.db.getRowsModified() }
      },
      get: (...params) => {
        const stmt = self.db.prepare(sql)
        stmt.bind(params)
        if (stmt.step()) {
          const result = stmt.getAsObject()
          stmt.free()
          return result
        }
        stmt.free()
        return undefined
      },
      all: (...params) => {
        const results = []
        const stmt = self.db.prepare(sql)
        stmt.bind(params)
        while (stmt.step()) {
          results.push(stmt.getAsObject())
        }
        stmt.free()
        return results
      }
    }
  }

  transaction(fn) {
    this.db.run('BEGIN TRANSACTION')
    try {
      fn()
      this.db.run('COMMIT')
      this.saveDatabase()
    } catch (error) {
      this.db.run('ROLLBACK')
      throw error
    }
  }

  insertMockData() {
    const userCount = this.prepare('SELECT COUNT(*) as count FROM users').get()
    if (userCount && userCount.count > 0) return

    const teachers = [
      { username: 'teacher1', password: '123456', name: '张教授', role: 'teacher' },
      { username: 'teacher2', password: '123456', name: '李教授', role: 'teacher' },
      { username: 'teacher3', password: '123456', name: '王教授', role: 'teacher' }
    ]

    const teacherIds = []
    teachers.forEach(teacher => {
      const result = this.prepare(`
        INSERT INTO users (username, password, name, role)
        VALUES (?, ?, ?, ?)
      `).run(teacher.username, teacher.password, teacher.name, teacher.role)
      teacherIds.push(result.lastInsertRowid)
    })

    const students = [
      { username: 'student1', password: '123456', name: '小明', role: 'student' },
      { username: 'student2', password: '123456', name: '小红', role: 'student' },
      { username: 'student3', password: '123456', name: '小刚', role: 'student' }
    ]

    students.forEach(student => {
      this.prepare(`
        INSERT INTO users (username, password, name, role)
        VALUES (?, ?, ?, ?)
      `).run(student.username, student.password, student.name, student.role)
    })

    const courses = [
      {
        name: '高等数学',
        teacher_id: teacherIds[0],
        teacher_name: '张教授',
        day_of_week: 1,
        start_time: '08:00',
        end_time: '09:40',
        location: '教学楼A101',
        capacity: 40,
        description: '微积分、线性代数等基础数学知识'
      },
      {
        name: '大学物理',
        teacher_id: teacherIds[1],
        teacher_name: '李教授',
        day_of_week: 2,
        start_time: '10:00',
        end_time: '11:40',
        location: '教学楼B202',
        capacity: 35,
        description: '力学、电磁学、光学等物理基础'
      },
      {
        name: '计算机编程',
        teacher_id: teacherIds[2],
        teacher_name: '王教授',
        day_of_week: 3,
        start_time: '14:00',
        end_time: '15:40',
        location: '计算机实验室C301',
        capacity: 30,
        description: 'Python、JavaScript等编程语言入门'
      },
      {
        name: '英语写作',
        teacher_id: teacherIds[0],
        teacher_name: '张教授',
        day_of_week: 4,
        start_time: '08:00',
        end_time: '09:40',
        location: '教学楼D102',
        capacity: 25,
        description: '学术论文写作与英语表达技巧'
      },
      {
        name: '数据结构',
        teacher_id: teacherIds[2],
        teacher_name: '王教授',
        day_of_week: 5,
        start_time: '10:00',
        end_time: '11:40',
        location: '计算机实验室C302',
        capacity: 30,
        description: '数组、链表、树、图等数据结构与算法'
      },
      {
        name: '线性代数',
        teacher_id: teacherIds[1],
        teacher_name: '李教授',
        day_of_week: 1,
        start_time: '14:00',
        end_time: '15:40',
        location: '教学楼A201',
        capacity: 35,
        description: '矩阵运算、向量空间、线性变换'
      }
    ]

    courses.forEach(course => {
      this.prepare(`
        INSERT INTO courses (name, teacher_id, teacher_name, day_of_week, start_time, end_time, location, capacity, enrolled, is_locked, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?)
      `).run(
        course.name, course.teacher_id, course.teacher_name, 
        course.day_of_week, course.start_time, course.end_time,
        course.location, course.capacity, course.description
      )
    })

    const today = new Date()
    const startDate = new Date(today.getFullYear(), today.getMonth(), 1).toISOString().split('T')[0]
    const endDate = new Date(today.getFullYear(), today.getMonth() + 1, 0).toISOString().split('T')[0]

    this.prepare(`
      INSERT INTO selection_periods (start_date, end_date, is_active)
      VALUES (?, ?, 1)
    `).run(startDate, endDate)

    this.saveDatabase()
  }

  getUserByUsernameAndPassword(username, password, role) {
    return this.prepare(`
      SELECT * FROM users 
      WHERE username = ? AND password = ? AND role = ?
    `).get(username, password, role)
  }

  registerUser(username, password, name, role) {
    const existing = this.prepare(`
      SELECT * FROM users WHERE username = ?
    `).get(username)

    if (existing) {
      return { success: false, message: '用户名已存在' }
    }

    try {
      const result = this.prepare(`
        INSERT INTO users (username, password, name, role)
        VALUES (?, ?, ?, ?)
      `).run(username, password, name, role)

      const newUser = this.prepare(`
        SELECT * FROM users WHERE id = ?
      `).get(result.lastInsertRowid)

      return { 
        success: true, 
        user: { 
          id: newUser.id, 
          username: newUser.username, 
          name: newUser.name, 
          role: newUser.role 
        } 
      }
    } catch (error) {
      return { success: false, message: '注册失败：' + error.message }
    }
  }

  getAllCourses() {
    return this.prepare(`
      SELECT *, (capacity - enrolled) as remaining 
      FROM courses
      ORDER BY day_of_week, start_time
    `).all()
  }

  getCoursesByTeacher(teacherId) {
    return this.prepare(`
      SELECT *, (capacity - enrolled) as remaining 
      FROM courses 
      WHERE teacher_id = ?
      ORDER BY day_of_week, start_time
    `).all(teacherId)
  }

  getCourseById(courseId) {
    return this.prepare(`
      SELECT *, (capacity - enrolled) as remaining 
      FROM courses 
      WHERE id = ?
    `).get(courseId)
  }

  createCourse(course) {
    return this.prepare(`
      INSERT INTO courses (name, teacher_id, teacher_name, day_of_week, start_time, end_time, location, capacity, enrolled, is_locked, description)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?)
    `).run(
      course.name, course.teacher_id, course.teacher_name,
      course.day_of_week, course.start_time, course.end_time,
      course.location, course.capacity, course.description
    )
  }

  updateCourse(course) {
    return this.prepare(`
      UPDATE courses 
      SET name = ?, day_of_week = ?, start_time = ?, 
          end_time = ?, location = ?, capacity = ?, 
          description = ?
      WHERE id = ?
    `).run(
      course.name, course.day_of_week, course.start_time,
      course.end_time, course.location, course.capacity,
      course.description, course.id
    )
  }

  deleteCourse(courseId) {
    this.prepare('DELETE FROM selections WHERE course_id = ?').run(courseId)
    return this.prepare('DELETE FROM courses WHERE id = ?').run(courseId)
  }

  getStudentSelections(studentId) {
    return this.prepare(`
      SELECT s.*, c.name as course_name, c.teacher_name, c.day_of_week, 
             c.start_time, c.end_time, c.location
      FROM selections s
      JOIN courses c ON s.course_id = c.id
      WHERE s.student_id = ?
      ORDER BY c.day_of_week, c.start_time
    `).all(studentId)
  }

  getCourseSelections(courseId) {
    return this.prepare(`
      SELECT s.*, u.name as student_name, u.username
      FROM selections s
      JOIN users u ON s.student_id = u.id
      WHERE s.course_id = ?
      ORDER BY s.selected_at
    `).all(courseId)
  }

  hasTimeConflict(studentId, courseId) {
    const targetCourse = this.getCourseById(courseId)
    if (!targetCourse) return false

    const studentCourses = this.prepare(`
      SELECT c.*
      FROM selections s
      JOIN courses c ON s.course_id = c.id
      WHERE s.student_id = ?
    `).all(studentId)

    for (const course of studentCourses) {
      if (course.id === courseId) continue
      
      if (course.day_of_week === targetCourse.day_of_week) {
        if (this.timeOverlap(
          course.start_time, course.end_time,
          targetCourse.start_time, targetCourse.end_time
        )) {
          return true
        }
      }
    }
    return false
  }

  timeOverlap(start1, end1, start2, end2) {
    const s1 = this.timeToMinutes(start1)
    const e1 = this.timeToMinutes(end1)
    const s2 = this.timeToMinutes(start2)
    const e2 = this.timeToMinutes(end2)
    
    return !(e1 <= s2 || e2 <= s1)
  }

  timeToMinutes(time) {
    const [hours, minutes] = time.split(':').map(Number)
    return hours * 60 + minutes
  }

  isInSelectionPeriod() {
    const period = this.getCurrentPeriod()
    if (!period || !period.is_active) return false

    const today = new Date().toISOString().split('T')[0]
    return today >= period.start_date && today <= period.end_date
  }

  selectCourse(studentId, courseId) {
    if (!this.isInSelectionPeriod()) {
      return { success: false, message: '当前不在选课周期内' }
    }

    const existing = this.prepare(`
      SELECT * FROM selections WHERE student_id = ? AND course_id = ?
    `).get(studentId, courseId)

    if (existing) {
      return { success: false, message: '您已选择该课程' }
    }

    const course = this.getCourseById(courseId)
    if (!course) {
      return { success: false, message: '课程不存在' }
    }

    if (course.is_locked) {
      return { success: false, message: '该课程已被锁定，无法选择' }
    }

    if (course.enrolled >= course.capacity) {
      return { success: false, message: '该课程名额已满' }
    }

    if (this.hasTimeConflict(studentId, courseId)) {
      return { success: false, message: '该课程与您已选课程时间冲突' }
    }

    try {
      this.transaction(() => {
        this.prepare(`
          INSERT INTO selections (student_id, course_id, selected_at)
          VALUES (?, ?, datetime('now', 'localtime'))
        `).run(studentId, courseId)

        this.prepare(`
          UPDATE courses SET enrolled = enrolled + 1 WHERE id = ?
        `).run(courseId)

        const updatedCourse = this.getCourseById(courseId)
        if (updatedCourse.enrolled >= updatedCourse.capacity) {
          this.prepare(`
            UPDATE courses SET is_locked = 1 WHERE id = ?
          `).run(courseId)
        }
      })

      return { success: true, message: '选课成功' }
    } catch (error) {
      return { success: false, message: '选课失败：' + error.message }
    }
  }

  dropCourse(studentId, courseId) {
    if (!this.isInSelectionPeriod()) {
      return { success: false, message: '当前不在选课周期内' }
    }

    const existing = this.prepare(`
      SELECT * FROM selections WHERE student_id = ? AND course_id = ?
    `).get(studentId, courseId)

    if (!existing) {
      return { success: false, message: '您未选择该课程' }
    }

    try {
      this.transaction(() => {
        this.prepare(`
          DELETE FROM selections WHERE student_id = ? AND course_id = ?
        `).run(studentId, courseId)

        this.prepare(`
          UPDATE courses SET enrolled = enrolled - 1, is_locked = 0 WHERE id = ?
        `).run(courseId)
      })

      return { success: true, message: '退课成功' }
    } catch (error) {
      return { success: false, message: '退课失败：' + error.message }
    }
  }

  getCurrentPeriod() {
    return this.prepare(`
      SELECT * FROM selection_periods WHERE is_active = 1 ORDER BY id DESC LIMIT 1
    `).get()
  }

  updatePeriod(period) {
    this.prepare('UPDATE selection_periods SET is_active = 0').run()
    
    return this.prepare(`
      INSERT INTO selection_periods (start_date, end_date, is_active, created_at)
      VALUES (?, ?, 1, datetime('now', 'localtime'))
    `).run(period.start_date, period.end_date)
  }

  close() {
    if (this.db) {
      this.db.close()
    }
  }
}

module.exports = CourseDatabase
