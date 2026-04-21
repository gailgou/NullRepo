const express = require('express');
const { body, validationResult } = require('express-validator');
const Class = require('../models/Class');
const Student = require('../models/Student');
const AttendanceRecord = require('../models/AttendanceRecord');
const LeaveApplication = require('../models/LeaveApplication');
const { authenticate, authorize } = require('../middleware/auth');
const { logOperation } = require('../middleware/logger');

const router = express.Router();

router.post('/set-date', authenticate, authorize('teacher'), [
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

    const classData = await Class.findOne({
      _id: classId,
      teacher: req.user._id
    });
    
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

    classData.attendanceDates.push({
      date: attendanceDate,
      isActive: false,
      startTime: startTime || '08:00',
      endTime: endTime || '17:00',
      lateThreshold: lateThreshold || 30
    });

    await classData.save();

    res.json({
      message: '考勤日期设置成功',
      attendanceDate: classData.attendanceDates[classData.attendanceDates.length - 1]
    });
  } catch (error) {
    res.status(500).json({ message: '设置考勤日期失败', error: error.message });
  }
});

router.post('/activate', authenticate, authorize('teacher'), [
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

    const classData = await Class.findOne({
      _id: classId,
      teacher: req.user._id
    }).populate('students');
    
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
    await classData.save();

    for (const student of classData.students) {
      const approvedLeave = await LeaveApplication.findOne({
        student: student._id,
        class: classId,
        status: 'approved',
        startDate: { $lte: attendanceDate },
        endDate: { $gte: attendanceDate }
      });

      const record = new AttendanceRecord({
        student: student._id,
        class: classId,
        date: attendanceDate,
        status: approvedLeave ? 'leave' : 'pending',
        leaveApplication: approvedLeave ? approvedLeave._id : null
      });
      await record.save();
    }

    res.json({
      message: '签到已激活，考勤记录已初始化',
      attendanceDate: classData.attendanceDates[dateIndex]
    });
  } catch (error) {
    res.status(500).json({ message: '激活签到失败', error: error.message });
  }
});

router.post('/end', authenticate, authorize('teacher'), [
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

    const classData = await Class.findOne({
      _id: classId,
      teacher: req.user._id
    });
    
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
    await classData.save();

    const result = await AttendanceRecord.updateMany(
      {
        class: classId,
        date: attendanceDate,
        status: 'pending'
      },
      { status: 'absent' }
    );

    res.json({
      message: `签到已结束，${result.modifiedCount} 名未签到学生标记为缺勤`,
      attendanceDate: classData.attendanceDates[dateIndex],
      updatedCount: result.modifiedCount
    });
  } catch (error) {
    res.status(500).json({ message: '结束签到失败', error: error.message });
  }
});

router.post('/check-in', authenticate, [
  body('classId').notEmpty().withMessage('班级ID不能为空'),
  logOperation('attendance', '学生签到')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { classId } = req.body;

    const student = await Student.findOne({ user: req.user._id });
    if (!student) {
      return res.status(404).json({ message: '学生信息不存在' });
    }

    const classData = await Class.findById(classId);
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

    let record = await AttendanceRecord.findOne({
      student: student._id,
      class: classId,
      date: today
    });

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

    record.checkInTime = now;
    record.status = status;
    await record.save();

    res.json({
      message: '签到成功',
      record,
      status: status === 'normal' ? '正常' : '迟到'
    });
  } catch (error) {
    res.status(500).json({ message: '签到失败', error: error.message });
  }
});

router.post('/check-out', authenticate, [
  body('classId').notEmpty().withMessage('班级ID不能为空'),
  logOperation('attendance', '学生签退')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { classId } = req.body;

    const student = await Student.findOne({ user: req.user._id });
    if (!student) {
      return res.status(404).json({ message: '学生信息不存在' });
    }

    const classData = await Class.findById(classId);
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

    let record = await AttendanceRecord.findOne({
      student: student._id,
      class: classId,
      date: today
    });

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
    if (now < endTime) {
      isEarlyLeave = true;
      if (record.status === 'normal') {
        record.status = 'early_leave';
      }
    }

    record.checkOutTime = now;
    await record.save();

    res.json({
      message: '签退成功',
      record,
      isEarlyLeave
    });
  } catch (error) {
    res.status(500).json({ message: '签退失败', error: error.message });
  }
});

router.get('/records', authenticate, async (req, res) => {
  try {
    const { classId, studentId, startDate, endDate, status } = req.query;
    
    let query = {};
    
    if (classId) query.class = classId;
    if (studentId) query.student = studentId;
    if (status) query.status = status;
    
    if (startDate || endDate) {
      query.date = {};
      if (startDate) query.date.$gte = new Date(startDate);
      if (endDate) query.date.$lte = new Date(endDate);
    }

    if (req.user.role === 'student') {
      const student = await Student.findOne({ user: req.user._id });
      if (student) {
        query.student = student._id;
      }
    }

    const records = await AttendanceRecord.find(query)
      .populate('student', 'name studentId')
      .populate('class', 'name')
      .sort({ date: -1, checkInTime: 1 });

    res.json({ records });
  } catch (error) {
    res.status(500).json({ message: '获取考勤记录失败', error: error.message });
  }
});

module.exports = router;
