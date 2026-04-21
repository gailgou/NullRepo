const express = require('express');
const { body, validationResult } = require('express-validator');
const Student = require('../models/Student');
const Class = require('../models/Class');
const User = require('../models/User');
const { authenticate, authorize } = require('../middleware/auth');
const { logOperation } = require('../middleware/logger');

const router = express.Router();

router.get('/', authenticate, async (req, res) => {
  try {
    let students;
    if (req.user.role === 'teacher') {
      const teacherClasses = await Class.find({ teacher: req.user._id });
      const classIds = teacherClasses.map(c => c._id);
      students = await Student.find({ class: { $in: classIds } })
        .populate('class', 'name')
        .populate('user', 'username email phone');
    } else {
      students = await Student.find()
        .populate('class', 'name')
        .populate('user', 'username email phone');
    }
    
    res.json({ students });
  } catch (error) {
    res.status(500).json({ message: '获取学生列表失败', error: error.message });
  }
});

router.get('/:id', authenticate, async (req, res) => {
  try {
    const student = await Student.findById(req.params.id)
      .populate('class', 'name teacher')
      .populate('user', 'username email phone');
    
    if (!student) {
      return res.status(404).json({ message: '学生不存在' });
    }
    
    res.json({ student });
  } catch (error) {
    res.status(500).json({ message: '获取学生信息失败', error: error.message });
  }
});

router.post('/', authenticate, authorize('teacher'), [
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

    const classData = await Class.findOne({
      _id: classId,
      teacher: req.user._id
    });
    
    if (!classData) {
      return res.status(404).json({ message: '班级不存在或您没有权限管理此班级' });
    }

    const existingStudent = await Student.findOne({ studentId });
    if (existingStudent) {
      return res.status(400).json({ message: '学号已存在' });
    }

    let user = null;
    if (username && password) {
      const existingUser = await User.findOne({ username });
      if (existingUser) {
        return res.status(400).json({ message: '用户名已存在' });
      }

      user = new User({
        username,
        password,
        name,
        role: 'student',
        email,
        phone
      });
      await user.save();
    }

    const student = new Student({
      name,
      studentId,
      gender: gender || '未知',
      phone,
      email,
      class: classId,
      user: user ? user._id : null
    });

    await student.save();
    
    classData.students.push(student._id);
    await classData.save();

    await student.populate('class', 'name');
    if (user) {
      await student.populate('user', 'username email phone');
    }

    res.status(201).json({
      message: '学生添加成功',
      student
    });
  } catch (error) {
    res.status(500).json({ message: '添加学生失败', error: error.message });
  }
});

router.put('/:id', authenticate, authorize('teacher'), [
  body('name').optional().notEmpty().withMessage('学生姓名不能为空'),
  logOperation('student', '更新学生信息')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { name, gender, phone, email } = req.body;
    
    const student = await Student.findById(req.params.id);
    if (!student) {
      return res.status(404).json({ message: '学生不存在' });
    }

    const classData = await Class.findOne({
      _id: student.class,
      teacher: req.user._id
    });
    
    if (!classData) {
      return res.status(403).json({ message: '您没有权限修改此学生信息' });
    }

    if (name) student.name = name;
    if (gender) student.gender = gender;
    if (phone) student.phone = phone;
    if (email) student.email = email;

    await student.save();
    await student.populate('class', 'name');
    await student.populate('user', 'username email phone');

    res.json({
      message: '学生信息更新成功',
      student
    });
  } catch (error) {
    res.status(500).json({ message: '更新学生信息失败', error: error.message });
  }
});

router.delete('/:id', authenticate, authorize('teacher'), [
  logOperation('student', '删除学生')
], async (req, res) => {
  try {
    const student = await Student.findById(req.params.id);
    if (!student) {
      return res.status(404).json({ message: '学生不存在' });
    }

    const classData = await Class.findOne({
      _id: student.class,
      teacher: req.user._id
    });
    
    if (!classData) {
      return res.status(403).json({ message: '您没有权限删除此学生' });
    }

    await Student.findByIdAndDelete(req.params.id);

    classData.students = classData.students.filter(
      id => id.toString() !== student._id.toString()
    );
    await classData.save();

    res.json({ message: '学生删除成功' });
  } catch (error) {
    res.status(500).json({ message: '删除学生失败', error: error.message });
  }
});

module.exports = router;
