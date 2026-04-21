require('dotenv').config();
const express = require('express');
const cors = require('cors');
const jwt = require('jsonwebtoken');
const { body, validationResult } = require('express-validator');
const db = require('./memoryDb');

const app = express();

app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

const JWT_SECRET = process.env.JWT_SECRET || 'kaoqin_jwt_secret_key_2024';
const JWT_EXPIRES_IN = process.env.JWT_EXPIRES_IN || '7d';

const authenticate = async (req, res, next) => {
  try {
    const token = req.header('Authorization')?.replace('Bearer ', '');
    if (!token) {
      return res.status(401).json({ message: '未提供认证令牌' });
    }
    
    const decoded = jwt.verify(token, JWT_SECRET);
    const user = db.findById('users', decoded.userId);
    
    if (!user) {
      return res.status(401).json({ message: '用户不存在' });
    }
    
    const userWithoutPassword = { ...user };
    delete userWithoutPassword.password;
    req.user = userWithoutPassword;
    next();
  } catch (error) {
    return res.status(401).json({ message: '认证失败', error: error.message });
  }
};

const authorize = (...roles) => {
  return (req, res, next) => {
    if (!roles.includes(req.user.role)) {
      return res.status(403).json({ message: '权限不足，无法访问此资源' });
    }
    next();
  };
};

const logOperation = (category, action) => {
  return async (req, res, next) => {
    const originalJson = res.json;
    res.json = async function(data) {
      if (res.statusCode >= 200 && res.statusCode < 300 && req.user) {
        await db.create('operationLogs', {
          user: req.user._id,
          role: req.user.role,
          action: action,
          category: category,
          details: { ...req.body, ...req.params, ...req.query },
          ip: req.ip,
          userAgent: req.headers['user-agent']
        });
      }
      return originalJson.call(this, data);
    };
    next();
  };
};

app.post('/api/auth/register', [
  body('username').isLength({ min: 3, max: 20 }).withMessage('用户名长度应为3-20个字符'),
  body('password').isLength({ min: 6 }).withMessage('密码至少6个字符'),
  body('name').notEmpty().withMessage('姓名不能为空'),
  body('role').isIn(['student', 'teacher']).withMessage('角色必须是student或teacher')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { username, password, name, role, email, phone } = req.body;

    const existingUser = db.findOne('users', { username });
    if (existingUser) {
      return res.status(400).json({ message: '用户名已存在' });
    }

    const user = await db.create('users', {
      username,
      password,
      name,
      role,
      email,
      phone
    });

    const userWithoutPassword = { ...user };
    delete userWithoutPassword.password;

    res.status(201).json({
      message: '注册成功',
      user: userWithoutPassword
    });
  } catch (error) {
    res.status(500).json({ message: '注册失败', error: error.message });
  }
});

app.post('/api/auth/login', [
  body('username').notEmpty().withMessage('用户名不能为空'),
  body('password').notEmpty().withMessage('密码不能为空')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { username, password } = req.body;

    const user = db.findOne('users', { username });
    if (!user) {
      await db.create('operationLogs', {
        user: null,
        role: null,
        action: '登录失败',
        category: 'login',
        details: { username, error: '用户不存在' }
      });
      return res.status(401).json({ message: '用户名或密码错误' });
    }

    const isMatch = await db.comparePassword(password, user.password);
    if (!isMatch) {
      await db.create('operationLogs', {
        user: user._id,
        role: user.role,
        action: '登录失败',
        category: 'login',
        details: { error: '密码错误' }
      });
      return res.status(401).json({ message: '用户名或密码错误' });
    }

    const token = jwt.sign(
      { userId: user._id, username: user.username, role: user.role },
      JWT_SECRET,
      { expiresIn: JWT_EXPIRES_IN }
    );

    await db.create('operationLogs', {
      user: user._id,
      role: user.role,
      action: '登录成功',
      category: 'login',
      details: { message: '用户成功登录' }
    });

    const userWithoutPassword = { ...user };
    delete userWithoutPassword.password;

    res.json({
      message: '登录成功',
      token,
      user: userWithoutPassword
    });
  } catch (error) {
    res.status(500).json({ message: '登录失败', error: error.message });
  }
});

app.get('/api/auth/profile', authenticate, async (req, res) => {
  try {
    const user = req.user;
    res.json({ user });
  } catch (error) {
    res.status(500).json({ message: '获取用户信息失败', error: error.message });
  }
});

app.put('/api/auth/profile', authenticate, [
  body('name').optional().notEmpty().withMessage('姓名不能为空'),
  body('email').optional().isEmail().withMessage('邮箱格式不正确')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { name, email, phone } = req.body;
    const user = db.update('users', req.user._id, { name, email, phone });
    
    if (!user) {
      return res.status(404).json({ message: '用户不存在' });
    }

    const userWithoutPassword = { ...user };
    delete userWithoutPassword.password;

    res.json({ message: '个人信息更新成功', user: userWithoutPassword });
  } catch (error) {
    res.status(500).json({ message: '更新个人信息失败', error: error.message });
  }
});

app.get('/api/classes', authenticate, async (req, res) => {
  try {
    let classes;
    if (req.user.role === 'teacher') {
      classes = db.find('classes', { teacher: req.user._id });
    } else {
      classes = db.find('classes');
    }
    
    const classesWithTeacher = classes.map(cls => {
      const teacher = db.findById('users', cls.teacher);
      const students = cls.students.map(studentId => {
        const student = db.findById('students', studentId);
        return student ? { _id: student._id, name: student.name, studentId: student.studentId } : null;
      }).filter(Boolean);
      
      return {
        ...cls,
        teacher: teacher ? { _id: teacher._id, name: teacher.name } : null,
        students
      };
    });
    
    res.json({ classes: classesWithTeacher });
  } catch (error) {
    res.status(500).json({ message: '获取班级列表失败', error: error.message });
  }
});

app.get('/api/classes/:id', authenticate, async (req, res) => {
  try {
    const classData = db.findById('classes', req.params.id);
    if (!classData) {
      return res.status(404).json({ message: '班级不存在' });
    }
    
    const teacher = db.findById('users', classData.teacher);
    const students = classData.students.map(studentId => {
      const student = db.findById('students', studentId);
      return student;
    }).filter(Boolean);
    
    res.json({
      class: {
        ...classData,
        teacher: teacher ? { _id: teacher._id, name: teacher.name } : null,
        students
      }
    });
  } catch (error) {
    res.status(500).json({ message: '获取班级信息失败', error: error.message });
  }
});

app.post('/api/classes', authenticate, authorize('teacher'), [
  body('name').notEmpty().withMessage('班级名称不能为空'),
  logOperation('class', '创建班级')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { name, description } = req.body;

    const newClass = await db.create('classes', {
      name,
      description,
      teacher: req.user._id,
      students: [],
      attendanceDates: []
    });

    const teacher = db.findById('users', req.user._id);
    
    res.status(201).json({
      message: '班级创建成功',
      class: {
        ...newClass,
        teacher: { _id: teacher._id, name: teacher.name }
      }
    });
  } catch (error) {
    res.status(500).json({ message: '创建班级失败', error: error.message });
  }
});

app.put('/api/classes/:id', authenticate, authorize('teacher'), [
  body('name').optional().notEmpty().withMessage('班级名称不能为空'),
  logOperation('class', '更新班级信息')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { name, description } = req.body;
    
    const classData = db.find('classes', {
      _id: req.params.id,
      teacher: req.user._id
    })[0];
    
    if (!classData) {
      return res.status(404).json({ message: '班级不存在或您没有权限修改此班级' });
    }

    const updated = db.update('classes', req.params.id, {
      name: name || classData.name,
      description: description !== undefined ? description : classData.description
    });

    const teacher = db.findById('users', req.user._id);
    
    res.json({
      message: '班级信息更新成功',
      class: {
        ...updated,
        teacher: { _id: teacher._id, name: teacher.name }
      }
    });
  } catch (error) {
    res.status(500).json({ message: '更新班级信息失败', error: error.message });
  }
});

app.delete('/api/classes/:id', authenticate, authorize('teacher'), [
  logOperation('class', '删除班级')
], async (req, res) => {
  try {
    const classData = db.find('classes', {
      _id: req.params.id,
      teacher: req.user._id
    })[0];
    
    if (!classData) {
      return res.status(404).json({ message: '班级不存在或您没有权限删除此班级' });
    }

    if (classData.students.length > 0) {
      return res.status(400).json({ message: '班级中还有学生，无法删除' });
    }

    db.remove('classes', req.params.id);

    res.json({ message: '班级删除成功' });
  } catch (error) {
    res.status(500).json({ message: '删除班级失败', error: error.message });
  }
});

app.get('/api/students', authenticate, async (req, res) => {
  try {
    let students;
    if (req.user.role === 'teacher') {
      const teacherClasses = db.find('classes', { teacher: req.user._id });
      const classIds = teacherClasses.map(c => c._id);
      students = db.find('students').filter(s => classIds.includes(s.class));
    } else {
      students = db.find('students');
    }
    
    const studentsWithClass = students.map(student => {
      const cls = db.findById('classes', student.class);
      const user = db.findById('users', student.user);
      return {
        ...student,
        class: cls ? { _id: cls._id, name: cls.name } : null,
        user: user ? { _id: user._id, username: user.username, email: user.email, phone: user.phone } : null
      };
    });
    
    res.json({ students: studentsWithClass });
  } catch (error) {
    res.status(500).json({ message: '获取学生列表失败', error: error.message });
  }
});

app.post('/api/students', authenticate, authorize('teacher'), [
  body('name').notEmpty().withMessage('学生姓名不能为空'),
  body('studentId').notEmpty().withMessage('学号不能为空'),
  body('classId').notEmpty().withMessage('班级ID不能为空'),
  logOperation('student', '添加学生')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { name, studentId, gender, phone, email, classId, username, password } = req.body;

    const classData = db.find('classes', {
      _id: classId,
      teacher: req.user._id
    })[0];
    
    if (!classData) {
      return res.status(404).json({ message: '班级不存在或您没有权限管理此班级' });
    }

    const existingStudent = db.findOne('students', { studentId });
    if (existingStudent) {
      return res.status(400).json({ message: '学号已存在' });
    }

    let userId = null;
    if (username && password) {
      const existingUser = db.findOne('users', { username });
      if (existingUser) {
        return res.status(400).json({ message: '用户名已存在' });
      }

      const newUser = await db.create('users', {
        username,
        password,
        name,
        role: 'student',
        email,
        phone
      });
      userId = newUser._id;
    }

    const newStudent = await db.create('students', {
      name,
      studentId,
      gender: gender || '未知',
      phone,
      email,
      class: classId,
      user: userId
    });

    classData.students.push(newStudent._id);
    db.update('classes', classId, { students: classData.students });

    const cls = db.findById('classes', classId);
    const user = userId ? db.findById('users', userId) : null;
    
    res.status(201).json({
      message: '学生添加成功',
      student: {
        ...newStudent,
        class: { _id: cls._id, name: cls.name },
        user: user ? { _id: user._id, username: user.username, email: user.email, phone: user.phone } : null
      }
    });
  } catch (error) {
    res.status(500).json({ message: '添加学生失败', error: error.message });
  }
});

app.put('/api/students/:id', authenticate, authorize('teacher'), [
  body('name').optional().notEmpty().withMessage('学生姓名不能为空'),
  logOperation('student', '更新学生信息')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { name, gender, phone, email } = req.body;
    
    const student = db.findById('students', req.params.id);
    if (!student) {
      return res.status(404).json({ message: '学生不存在' });
    }

    const classData = db.find('classes', {
      _id: student.class,
      teacher: req.user._id
    })[0];
    
    if (!classData) {
      return res.status(403).json({ message: '您没有权限修改此学生信息' });
    }

    const updated = db.update('students', req.params.id, {
      name: name || student.name,
      gender: gender || student.gender,
      phone: phone || student.phone,
      email: email || student.email
    });

    const cls = db.findById('classes', updated.class);
    const user = updated.user ? db.findById('users', updated.user) : null;
    
    res.json({
      message: '学生信息更新成功',
      student: {
        ...updated,
        class: { _id: cls._id, name: cls.name },
        user: user ? { _id: user._id, username: user.username, email: user.email, phone: user.phone } : null
      }
    });
  } catch (error) {
    res.status(500).json({ message: '更新学生信息失败', error: error.message });
  }
});

app.delete('/api/students/:id', authenticate, authorize('teacher'), [
  logOperation('student', '删除学生')
], async (req, res) => {
  try {
    const student = db.findById('students', req.params.id);
    if (!student) {
      return res.status(404).json({ message: '学生不存在' });
    }

    const classData = db.find('classes', {
      _id: student.class,
      teacher: req.user._id
    })[0];
    
    if (!classData) {
      return res.status(403).json({ message: '您没有权限删除此学生' });
    }

    db.remove('students', req.params.id);

    classData.students = classData.students.filter(id => id !== student._id);
    db.update('classes', classData._id, { students: classData.students });

    res.json({ message: '学生删除成功' });
  } catch (error) {
    res.status(500).json({ message: '删除学生失败', error: error.message });
  }
});

app.post('/api/attendance/set-date', authenticate, authorize('teacher'), [
  body('classId').notEmpty().withMessage('班级ID不能为空'),
  body('date').notEmpty().withMessage('考勤日期不能为空'),
  logOperation('attendance', '设置考勤日期')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { classId, date, startTime, endTime, lateThreshold } = req.body;

    const classData = db.find('classes', {
      _id: classId,
      teacher: req.user._id
    })[0];
    
    if (!classData) {
      return res.status(404).json({ message: '班级不存在或您没有权限管理此班级' });
    }

    const attendanceDate = new Date(date);
    attendanceDate.setHours(0, 0, 0, 0);

    const existingDate = classData.attendanceDates.find(
      d => new Date(d.date).toDateString() === attendanceDate.toDateString()
    );

    if (existingDate) {
      return res.status(400).json({ message: '该日期已设置考勤' });
    }

    const newAttendanceDate = {
      date: attendanceDate,
      isActive: false,
      startTime: startTime || '08:00',
      endTime: endTime || '17:00',
      lateThreshold: lateThreshold || 30
    };

    classData.attendanceDates.push(newAttendanceDate);
    db.update('classes', classId, { attendanceDates: classData.attendanceDates });

    res.json({
      message: '考勤日期设置成功',
      attendanceDate: newAttendanceDate
    });
  } catch (error) {
    res.status(500).json({ message: '设置考勤日期失败', error: error.message });
  }
});

app.post('/api/attendance/activate', authenticate, authorize('teacher'), [
  body('classId').notEmpty().withMessage('班级ID不能为空'),
  body('date').notEmpty().withMessage('考勤日期不能为空'),
  logOperation('attendance', '发起当日签到')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { classId, date } = req.body;

    const classData = db.find('classes', {
      _id: classId,
      teacher: req.user._id
    })[0];
    
    if (!classData) {
      return res.status(404).json({ message: '班级不存在或您没有权限管理此班级' });
    }

    const attendanceDate = new Date(date);
    attendanceDate.setHours(0, 0, 0, 0);

    const dateIndex = classData.attendanceDates.findIndex(
      d => new Date(d.date).toDateString() === attendanceDate.toDateString()
    );

    if (dateIndex === -1) {
      return res.status(404).json({ message: '该日期未设置考勤' });
    }

    if (classData.attendanceDates[dateIndex].isActive) {
      return res.status(400).json({ message: '该日期签到已激活' });
    }

    classData.attendanceDates[dateIndex].isActive = true;
    db.update('classes', classId, { attendanceDates: classData.attendanceDates });

    for (const studentId of classData.students) {
      const approvedLeaves = db.find('leaveApplications', {
        student: studentId,
        class: classId,
        status: 'approved'
      }).filter(leave => {
        const start = new Date(leave.startDate);
        const end = new Date(leave.endDate);
        return attendanceDate >= start && attendanceDate <= end;
      });

      await db.create('attendanceRecords', {
        student: studentId,
        class: classId,
        date: attendanceDate,
        status: approvedLeaves.length > 0 ? 'leave' : 'pending',
        leaveApplication: approvedLeaves.length > 0 ? approvedLeaves[0]._id : null
      });
    }

    res.json({
      message: '签到已激活，考勤记录已初始化',
      attendanceDate: classData.attendanceDates[dateIndex]
    });
  } catch (error) {
    res.status(500).json({ message: '激活签到失败', error: error.message });
  }
});

app.post('/api/attendance/end', authenticate, authorize('teacher'), [
  body('classId').notEmpty().withMessage('班级ID不能为空'),
  body('date').notEmpty().withMessage('考勤日期不能为空'),
  logOperation('attendance', '结束当日签到')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { classId, date } = req.body;

    const classData = db.find('classes', {
      _id: classId,
      teacher: req.user._id
    })[0];
    
    if (!classData) {
      return res.status(404).json({ message: '班级不存在或您没有权限管理此班级' });
    }

    const attendanceDate = new Date(date);
    attendanceDate.setHours(0, 0, 0, 0);

    const dateIndex = classData.attendanceDates.findIndex(
      d => new Date(d.date).toDateString() === attendanceDate.toDateString()
    );

    if (dateIndex === -1) {
      return res.status(404).json({ message: '该日期未设置考勤' });
    }

    if (!classData.attendanceDates[dateIndex].isActive) {
      return res.status(400).json({ message: '该日期签到尚未激活' });
    }

    classData.attendanceDates[dateIndex].isActive = false;
    db.update('classes', classId, { attendanceDates: classData.attendanceDates });

    const records = db.find('attendanceRecords', {
      class: classId
    }).filter(r => {
      const recordDate = new Date(r.date);
      recordDate.setHours(0, 0, 0, 0);
      return recordDate.getTime() === attendanceDate.getTime();
    });

    let updatedCount = 0;
    for (const record of records) {
      if (record.status === 'pending') {
        db.update('attendanceRecords', record._id, { status: 'absent' });
        updatedCount++;
      }
    }

    res.json({
      message: `签到已结束，${updatedCount} 名未签到学生标记为缺勤`,
      attendanceDate: classData.attendanceDates[dateIndex],
      updatedCount
    });
  } catch (error) {
    res.status(500).json({ message: '结束签到失败', error: error.message });
  }
});

app.post('/api/attendance/check-in', authenticate, [
  body('classId').notEmpty().withMessage('班级ID不能为空'),
  logOperation('attendance', '学生签到')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { classId } = req.body;

    const student = db.findOne('students', { user: req.user._id });
    if (!student) {
      return res.status(404).json({ message: '学生信息不存在' });
    }

    const classData = db.findById('classes', classId);
    if (!classData) {
      return res.status(404).json({ message: '班级不存在' });
    }

    const today = new Date();
    today.setHours(0, 0, 0, 0);

    const activeDate = classData.attendanceDates.find(
      d => new Date(d.date).toDateString() === today.toDateString() && d.isActive
    );

    if (!activeDate) {
      return res.status(400).json({ message: '今日未开放签到' });
    }

    let record = db.find('attendanceRecords', {
      student: student._id,
      class: classId
    }).find(r => new Date(r.date).toDateString() === today.toDateString());

    if (!record) {
      return res.status(404).json({ message: '考勤记录不存在' });
    }

    if (record.status === 'leave') {
      return res.status(400).json({ message: '您今日已请假，无需签到' });
    }

    if (record.checkInTime) {
      return res.status(400).json({ message: '您今日已签到' });
    }

    const now = new Date();
    const [startHour, startMinute] = activeDate.startTime.split(':').map(Number);
    const startTime = new Date(today);
    startTime.setHours(startHour, startMinute, 0, 0);

    const lateTime = new Date(startTime.getTime() + activeDate.lateThreshold * 60000);

    let status = 'normal';
    if (now > lateTime) {
      status = 'late';
    }

    const updated = db.update('attendanceRecords', record._id, {
      checkInTime: now,
      status
    });

    res.json({
      message: '签到成功',
      record: updated,
      status: status === 'normal' ? '正常' : '迟到'
    });
  } catch (error) {
    res.status(500).json({ message: '签到失败', error: error.message });
  }
});

app.post('/api/attendance/check-out', authenticate, [
  body('classId').notEmpty().withMessage('班级ID不能为空'),
  logOperation('attendance', '学生签退')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { classId } = req.body;

    const student = db.findOne('students', { user: req.user._id });
    if (!student) {
      return res.status(404).json({ message: '学生信息不存在' });
    }

    const classData = db.findById('classes', classId);
    if (!classData) {
      return res.status(404).json({ message: '班级不存在' });
    }

    const today = new Date();
    today.setHours(0, 0, 0, 0);

    const activeDate = classData.attendanceDates.find(
      d => new Date(d.date).toDateString() === today.toDateString() && d.isActive
    );

    if (!activeDate) {
      return res.status(400).json({ message: '今日未开放签到' });
    }

    let record = db.find('attendanceRecords', {
      student: student._id,
      class: classId
    }).find(r => new Date(r.date).toDateString() === today.toDateString());

    if (!record) {
      return res.status(404).json({ message: '考勤记录不存在' });
    }

    if (!record.checkInTime) {
      return res.status(400).json({ message: '您还未签到，无法签退' });
    }

    if (record.checkOutTime) {
      return res.status(400).json({ message: '您今日已签退' });
    }

    const now = new Date();
    const [endHour, endMinute] = activeDate.endTime.split(':').map(Number);
    const endTime = new Date(today);
    endTime.setHours(endHour, endMinute, 0, 0);

    let isEarlyLeave = false;
    let newStatus = record.status;
    if (now < endTime) {
      isEarlyLeave = true;
      if (record.status === 'normal') {
        newStatus = 'early_leave';
      }
    }

    const updated = db.update('attendanceRecords', record._id, {
      checkOutTime: now,
      status: newStatus
    });

    res.json({
      message: '签退成功',
      record: updated,
      isEarlyLeave
    });
  } catch (error) {
    res.status(500).json({ message: '签退失败', error: error.message });
  }
});

app.get('/api/attendance/records', authenticate, async (req, res) => {
  try {
    const { classId, studentId, startDate, endDate, status } = req.query;
    
    let records = db.find('attendanceRecords');
    
    if (classId) records = records.filter(r => r.class === classId);
    if (studentId) records = records.filter(r => r.student === studentId);
    if (status) records = records.filter(r => r.status === status);
    
    if (startDate) {
      const start = new Date(startDate);
      records = records.filter(r => new Date(r.date) >= start);
    }
    if (endDate) {
      const end = new Date(endDate);
      records = records.filter(r => new Date(r.date) <= end);
    }

    if (req.user.role === 'student') {
      const student = db.findOne('students', { user: req.user._id });
      if (student) {
        records = records.filter(r => r.student === student._id);
      }
    }

    const recordsWithDetails = records.map(record => {
      const student = db.findById('students', record.student);
      const cls = db.findById('classes', record.class);
      return {
        ...record,
        student: student ? { _id: student._id, name: student.name, studentId: student.studentId } : null,
        class: cls ? { _id: cls._id, name: cls.name } : null
      };
    }).sort((a, b) => new Date(b.date) - new Date(a.date));

    res.json({ records: recordsWithDetails });
  } catch (error) {
    res.status(500).json({ message: '获取考勤记录失败', error: error.message });
  }
});

app.post('/api/leaves', authenticate, [
  body('classId').notEmpty().withMessage('班级ID不能为空'),
  body('type').isIn(['病假', '事假', '公假', '其他']).withMessage('请假类型无效'),
  body('startDate').notEmpty().withMessage('开始日期不能为空'),
  body('endDate').notEmpty().withMessage('结束日期不能为空'),
  body('reason').notEmpty().withMessage('请假原因不能为空'),
  logOperation('leave', '提交请假申请')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { classId, type, durationType, durationValue, startDate, endDate, reason } = req.body;

    const student = db.findOne('students', { user: req.user._id });
    if (!student) {
      return res.status(404).json({ message: '学生信息不存在' });
    }

    const classData = db.findById('classes', classId);
    if (!classData) {
      return res.status(404).json({ message: '班级不存在' });
    }

    const start = new Date(startDate);
    const end = new Date(endDate);
    
    if (start > end) {
      return res.status(400).json({ message: '开始日期不能晚于结束日期' });
    }

    const durationDays = Math.ceil((end - start) / (1000 * 60 * 60 * 24)) + 1;

    const application = await db.create('leaveApplications', {
      student: student._id,
      class: classId,
      type,
      duration: {
        type: durationType || '天',
        value: durationValue || durationDays
      },
      startDate: start,
      endDate: end,
      reason,
      status: 'pending',
      teacher: null,
      comment: null,
      operationLogs: [{
        operator: req.user._id,
        action: '提交请假申请',
        details: `提交${type}申请，时间：${startDate} 至 ${endDate}`,
        timestamp: new Date()
      }]
    });

    const studentData = db.findById('students', student._id);
    const cls = db.findById('classes', classId);
    
    res.status(201).json({
      message: '请假申请提交成功',
      application: {
        ...application,
        student: studentData ? { _id: studentData._id, name: studentData.name, studentId: studentData.studentId } : null,
        class: cls ? { _id: cls._id, name: cls.name } : null,
        teacher: null
      }
    });
  } catch (error) {
    res.status(500).json({ message: '提交请假申请失败', error: error.message });
  }
});

app.get('/api/leaves', authenticate, async (req, res) => {
  try {
    const { status, classId, startDate, endDate } = req.query;
    
    let applications = db.find('leaveApplications');
    
    if (status) applications = applications.filter(a => a.status === status);
    if (classId) applications = applications.filter(a => a.class === classId);
    
    if (startDate) {
      const start = new Date(startDate);
      applications = applications.filter(a => new Date(a.startDate) >= start);
    }
    if (endDate) {
      const end = new Date(endDate);
      applications = applications.filter(a => new Date(a.startDate) <= end);
    }

    if (req.user.role === 'student') {
      const student = db.findOne('students', { user: req.user._id });
      if (student) {
        applications = applications.filter(a => a.student === student._id);
      }
    }

    if (req.user.role === 'teacher') {
      const teacherClasses = db.find('classes', { teacher: req.user._id });
      const classIds = teacherClasses.map(c => c._id);
      applications = applications.filter(a => classIds.includes(a.class));
    }

    const appsWithDetails = applications.map(app => {
      const student = db.findById('students', app.student);
      const cls = db.findById('classes', app.class);
      const teacher = app.teacher ? db.findById('users', app.teacher) : null;
      return {
        ...app,
        student: student ? { _id: student._id, name: student.name, studentId: student.studentId } : null,
        class: cls ? { _id: cls._id, name: cls.name } : null,
        teacher: teacher ? { _id: teacher._id, name: teacher.name } : null
      };
    }).sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));

    res.json({ applications: appsWithDetails });
  } catch (error) {
    res.status(500).json({ message: '获取请假申请失败', error: error.message });
  }
});

app.get('/api/leaves/:id', authenticate, async (req, res) => {
  try {
    const application = db.findById('leaveApplications', req.params.id);
    if (!application) {
      return res.status(404).json({ message: '请假申请不存在' });
    }

    if (req.user.role === 'student') {
      const student = db.findOne('students', { user: req.user._id });
      if (student && application.student !== student._id) {
        return res.status(403).json({ message: '您没有权限查看此申请' });
      }
    }

    if (req.user.role === 'teacher') {
      const classData = db.findById('classes', application.class);
      if (classData && classData.teacher !== req.user._id) {
        return res.status(403).json({ message: '您没有权限查看此申请' });
      }
    }

    const student = db.findById('students', application.student);
    const cls = db.findById('classes', application.class);
    const teacher = application.teacher ? db.findById('users', application.teacher) : null;

    res.json({
      application: {
        ...application,
        student: student ? { _id: student._id, name: student.name, studentId: student.studentId, gender: student.gender, phone: student.phone, email: student.email } : null,
        class: cls ? { _id: cls._id, name: cls.name, teacher: cls.teacher } : null,
        teacher: teacher ? { _id: teacher._id, name: teacher.name } : null
      }
    });
  } catch (error) {
    res.status(500).json({ message: '获取请假申请详情失败', error: error.message });
  }
});

app.put('/api/leaves/:id/approve', authenticate, authorize('teacher'), [
  logOperation('approval', '审批请假申请')
], async (req, res) => {
  try {
    const { comment } = req.body;

    const application = db.findById('leaveApplications', req.params.id);
    if (!application) {
      return res.status(404).json({ message: '请假申请不存在' });
    }

    if (application.status !== 'pending') {
      return res.status(400).json({ message: '此申请已被处理' });
    }

    const classData = db.findById('classes', application.class);
    if (!classData || classData.teacher !== req.user._id) {
      return res.status(403).json({ message: '您没有权限审批此申请' });
    }

    const operationLogs = application.operationLogs || [];
    operationLogs.push({
      operator: req.user._id,
      action: '批准请假',
      details: comment || '批准请假申请',
      timestamp: new Date()
    });

    const updated = db.update('leaveApplications', req.params.id, {
      status: 'approved',
      teacher: req.user._id,
      comment: comment || null,
      updatedAt: new Date(),
      operationLogs
    });


    const leaveStart = new Date(updated.startDate);
    const leaveEnd = new Date(updated.endDate);
    leaveStart.setHours(0, 0, 0, 0);
    leaveEnd.setHours(23, 59, 59, 999);

    const records = db.find('attendanceRecords', {
      student: updated.student,
      class: updated.class
    });

    for (const record of records) {
      const recordDate = new Date(record.date);
      recordDate.setHours(0, 0, 0, 0);
      
      if (recordDate >= leaveStart && recordDate <= leaveEnd) {
        if (record.status === 'absent' || record.status === 'pending') {
          db.update('attendanceRecords', record._id, {
            status: 'leave',
            leaveApplication: updated._id
          });
        }
      }
    }
    const student = db.findById('students', updated.student);
    const cls = db.findById('classes', updated.class);
    const teacher = db.findById('users', req.user._id);

    res.json({
      message: '请假申请已批准',
      application: {
        ...updated,
        student: student ? { _id: student._id, name: student.name, studentId: student.studentId } : null,
        class: cls ? { _id: cls._id, name: cls.name } : null,
        teacher: teacher ? { _id: teacher._id, name: teacher.name } : null
      }
    });
  } catch (error) {
    res.status(500).json({ message: '审批请假申请失败', error: error.message });
  }
});

app.put('/api/leaves/:id/reject', authenticate, authorize('teacher'), [
  body('comment').notEmpty().withMessage('驳回原因不能为空'),
  logOperation('approval', '驳回请假申请')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { comment } = req.body;

    const application = db.findById('leaveApplications', req.params.id);
    if (!application) {
      return res.status(404).json({ message: '请假申请不存在' });
    }

    if (application.status !== 'pending') {
      return res.status(400).json({ message: '此申请已被处理' });
    }

    const classData = db.findById('classes', application.class);
    if (!classData || classData.teacher !== req.user._id) {
      return res.status(403).json({ message: '您没有权限审批此申请' });
    }

    const operationLogs = application.operationLogs || [];
    operationLogs.push({
      operator: req.user._id,
      action: '驳回请假',
      details: comment,
      timestamp: new Date()
    });

    const updated = db.update('leaveApplications', req.params.id, {
      status: 'rejected',
      teacher: req.user._id,
      comment: comment,
      updatedAt: new Date(),
      operationLogs
    });

    const student = db.findById('students', updated.student);
    const cls = db.findById('classes', updated.class);
    const teacher = db.findById('users', req.user._id);

    res.json({
      message: '请假申请已驳回',
      application: {
        ...updated,
        student: student ? { _id: student._id, name: student.name, studentId: student.studentId } : null,
        class: cls ? { _id: cls._id, name: cls.name } : null,
        teacher: teacher ? { _id: teacher._id, name: teacher.name } : null
      }
    });
  } catch (error) {
    res.status(500).json({ message: '驳回请假申请失败', error: error.message });
  }
});

app.get('/api/statistics/dashboard', authenticate, async (req, res) => {
  try {
    const classes = db.find('classes');
    const students = db.find('students');
    const records = db.find('attendanceRecords');
    const leaves = db.find('leaveApplications');

    const normalCount = records.filter(r => r.status === 'normal').length;
    const lateCount = records.filter(r => r.status === 'late').length;
    const earlyLeaveCount = records.filter(r => r.status === 'early_leave').length;
    const absentCount = records.filter(r => r.status === 'absent').length;
    const leaveCount = records.filter(r => r.status === 'leave').length;
    const pendingCount = records.filter(r => r.status === 'pending').length;

    const finalRecords = records.length - pendingCount;
    const totalAttendance = normalCount + lateCount + earlyLeaveCount + leaveCount;
    const attendanceRate = finalRecords > 0 ? ((totalAttendance / finalRecords) * 100).toFixed(1) : 0;

    res.json({
      dashboard: {
        classCount: classes.length,
        studentCount: students.length,
        attendanceRecordCount: records.length,
        leaveApplicationCount: leaves.length,
        pendingLeaveCount: leaves.filter(l => l.status === 'pending').length,
        attendanceRate: parseFloat(attendanceRate),
        statusCounts: {
          normal: normalCount,
          late: lateCount,
          early_leave: earlyLeaveCount,
          absent: absentCount,
          leave: leaveCount,
          pending: pendingCount
        }
      }
    });
  } catch (error) {
    res.status(500).json({ message: '获取仪表板数据失败', error: error.message });
  }
});

app.get('/api/statistics/class/:classId', authenticate, async (req, res) => {
  try {
    const { classId } = req.params;
    const { startDate, endDate } = req.query;

    const classData = db.findById('classes', classId);
    if (!classData) {
      return res.status(404).json({ message: '班级不存在' });
    }

    let records = db.find('attendanceRecords', { class: classId });
    
    if (startDate) {
      const start = new Date(startDate);
      records = records.filter(r => new Date(r.date) >= start);
    }
    if (endDate) {
      const end = new Date(endDate);
      records = records.filter(r => new Date(r.date) <= end);
    }

    const normalCount = records.filter(r => r.status === 'normal').length;
    const lateCount = records.filter(r => r.status === 'late').length;
    const earlyLeaveCount = records.filter(r => r.status === 'early_leave').length;
    const absentCount = records.filter(r => r.status === 'absent').length;
    const leaveCount = records.filter(r => r.status === 'leave').length;
    const pendingCount = records.filter(r => r.status === 'pending').length;

    const finalRecords = records.length - pendingCount;

    const studentStats = [];
    for (const studentId of classData.students) {
      const studentRecords = records.filter(r => r.student === studentId);
      const studentNormalCount = studentRecords.filter(r => r.status === 'normal').length;
      const studentLateCount = studentRecords.filter(r => r.status === 'late').length;
      const studentEarlyLeaveCount = studentRecords.filter(r => r.status === 'early_leave').length;
      const studentAbsentCount = studentRecords.filter(r => r.status === 'absent').length;
      const studentLeaveCount = studentRecords.filter(r => r.status === 'leave').length;
      const studentPendingCount = studentRecords.filter(r => r.status === 'pending').length;
      
      const total = studentRecords.length;
      const studentFinal = total - studentPendingCount;
      const presentCount = studentNormalCount + studentLateCount + studentEarlyLeaveCount + studentLeaveCount;
      const rate = studentFinal > 0 ? ((presentCount / studentFinal) * 100).toFixed(1) : 0;

      const student = db.findById('students', studentId);
      studentStats.push({
        student: student ? { _id: student._id, name: student.name, studentId: student.studentId } : null,
        totalRecords: total,
        normal: studentNormalCount,
        late: studentLateCount,
        early_leave: studentEarlyLeaveCount,
        absent: studentAbsentCount,
        leave: studentLeaveCount,
        pending: studentPendingCount,
        attendanceRate: parseFloat(rate)
      });
    }

    studentStats.sort((a, b) => b.attendanceRate - a.attendanceRate);

    res.json({
      statistics: {
        class: classData,
        totalRecords: records.length,
        statusCounts: {
          normal: normalCount,
          late: lateCount,
          early_leave: earlyLeaveCount,
          absent: absentCount,
          leave: leaveCount,
          pending: pendingCount
        },
        studentStats
      }
    });
  } catch (error) {
    res.status(500).json({ message: '获取班级统计失败', error: error.message });
  }
});

app.get('/api/statistics/student/:studentId', authenticate, async (req, res) => {
  try {
    const { studentId } = req.params;
    const { startDate, endDate } = req.query;

    const student = db.findById('students', studentId);
    if (!student) {
      return res.status(404).json({ message: '学生不存在' });
    }

    if (req.user.role === 'student') {
      const currentStudent = db.findOne('students', { user: req.user._id });
      if (currentStudent && currentStudent._id !== studentId) {
        return res.status(403).json({ message: '您没有权限查看此学生的统计' });
      }
    }

    let records = db.find('attendanceRecords', { student: studentId });
    
    if (startDate) {
      const start = new Date(startDate);
      records = records.filter(r => new Date(r.date) >= start);
    }
    if (endDate) {
      const end = new Date(endDate);
      records = records.filter(r => new Date(r.date) <= end);
    }

    const normalCount = records.filter(r => r.status === 'normal').length;
    const lateCount = records.filter(r => r.status === 'late').length;
    const earlyLeaveCount = records.filter(r => r.status === 'early_leave').length;
    const absentCount = records.filter(r => r.status === 'absent').length;
    const leaveCount = records.filter(r => r.status === 'leave').length;
    const pendingCount = records.filter(r => r.status === 'pending').length;

    const total = records.length;
    const finalRecords = total - pendingCount;
    const presentCount = normalCount + lateCount + earlyLeaveCount + leaveCount;
    const rate = finalRecords > 0 ? ((presentCount / finalRecords) * 100).toFixed(1) : 0;

    res.json({
      statistics: {
        student: student,
        totalRecords: total,
        attendanceRate: parseFloat(rate),
        statusCounts: {
          normal: normalCount,
          late: lateCount,
          early_leave: earlyLeaveCount,
          absent: absentCount,
          leave: leaveCount,
          pending: pendingCount
        },
        records: records.sort((a, b) => new Date(b.date) - new Date(a.date))
      }
    });
  } catch (error) {
    res.status(500).json({ message: '获取学生统计失败', error: error.message });
  }
});

app.get('/api/logs', authenticate, async (req, res) => {
  try {
    const { category, startDate, endDate, page = 1, limit = 20 } = req.query;
    
    let logs = db.find('operationLogs');
    
    if (category) logs = logs.filter(l => l.category === category);
    if (startDate) {
      const start = new Date(startDate);
      logs = logs.filter(l => new Date(l.createdAt) >= start);
    }
    if (endDate) {
      const end = new Date(endDate);
      logs = logs.filter(l => new Date(l.createdAt) <= end);
    }

    const totalItems = logs.length;
    const totalPages = Math.ceil(totalItems / limit);
    const startIndex = (page - 1) * limit;
    const paginatedLogs = logs.slice(startIndex, startIndex + parseInt(limit));

    const logsWithUsers = paginatedLogs.map(log => {
      const user = log.user ? db.findById('users', log.user) : null;
      return {
        ...log,
        user: user ? { _id: user._id, name: user.name, role: user.role } : null
      };
    }).sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));

    res.json({
      logs: logsWithUsers,
      pagination: {
        currentPage: parseInt(page),
        itemsPerPage: parseInt(limit),
        totalItems,
        totalPages
      }
    });
  } catch (error) {
    res.status(500).json({ message: '获取操作日志失败', error: error.message });
  }
});

app.get('/api/logs/categories', authenticate, async (req, res) => {
  try {
    const logs = db.find('operationLogs');
    const categories = [...new Set(logs.map(l => l.category))];
    res.json({ categories });
  } catch (error) {
    res.status(500).json({ message: '获取日志分类失败', error: error.message });
  }
});

app.get('/api/logs/my-logs', authenticate, async (req, res) => {
  try {
    const { page = 1, limit = 20 } = req.query;
    
    let logs = db.find('operationLogs', { user: req.user._id });

    const totalItems = logs.length;
    const totalPages = Math.ceil(totalItems / limit);
    const startIndex = (page - 1) * limit;
    const paginatedLogs = logs.slice(startIndex, startIndex + parseInt(limit));

    const logsWithUsers = paginatedLogs.map(log => {
      const user = log.user ? db.findById('users', log.user) : null;
      return {
        ...log,
        user: user ? { _id: user._id, name: user.name, role: user.role } : null
      };
    }).sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));

    res.json({
      logs: logsWithUsers,
      pagination: {
        currentPage: parseInt(page),
        itemsPerPage: parseInt(limit),
        totalItems,
        totalPages
      }
    });
  } catch (error) {
    res.status(500).json({ message: '获取我的操作日志失败', error: error.message });
  }
});

app.get('/api/health', (req, res) => {
  res.json({
    status: 'OK',
    timestamp: new Date().toISOString(),
    message: '考勤系统服务运行正常（内存数据库模式）',
    database: 'In-Memory'
  });
});

app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).json({
    message: '服务器内部错误',
    error: err.message
  });
});

app.use((req, res) => {
  res.status(404).json({
    message: '请求的资源不存在'
  });
});

const PORT = process.env.PORT || 3000;

app.listen(PORT, () => {
  console.log(`🚀 服务器运行在端口 ${PORT}`);
  console.log(`📍 API 地址: http://localhost:${PORT}/api`);
  console.log(`💾 数据库模式: 内存数据库 (无需MongoDB)`);
  console.log(`👤 已预置示例账号:`);
  console.log(`   - 教师: teacher1 / 123456`);
  console.log(`   - 学生: student1 / 123456`);
  console.log(`   - 学生: student2 / 123456`);
});
