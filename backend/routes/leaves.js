const express = require('express');
const { body, validationResult } = require('express-validator');
const Student = require('../models/Student');
const Class = require('../models/Class');
const LeaveApplication = require('../models/LeaveApplication');
const AttendanceRecord = require('../models/AttendanceRecord');
const { authenticate, authorize } = require('../middleware/auth');
const { logOperation } = require('../middleware/logger');

const router = express.Router();

router.post('/', authenticate, [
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

    const student = await Student.findOne({ user: req.user._id });
    if (!student) {
      return res.status(404).json({ message: '学生信息不存在' });
    }

    const classData = await Class.findById(classId);
    if (!classData) {
      return res.status(404).json({ message: '班级不存在' });
    }

    const start = new Date(startDate);
    const end = new Date(endDate);
    
    if (start > end) {
      return res.status(400).json({ message: '开始日期不能晚于结束日期' });
    }

    const durationDays = Math.ceil((end - start) / (1000 * 60 * 60 * 24)) + 1;

    const application = new LeaveApplication({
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
      operationLogs: [{
        operator: req.user._id,
        action: '提交请假申请',
        details: `提交${type}申请，时间：${startDate} 至 ${endDate}`
      }]
    });

    await application.save();
    await application.populate('student', 'name studentId');
    await application.populate('class', 'name');

    res.status(201).json({
      message: '请假申请提交成功',
      application
    });
  } catch (error) {
    res.status(500).json({ message: '提交请假申请失败', error: error.message });
  }
});

router.get('/', authenticate, async (req, res) => {
  try {
    const { status, classId, startDate, endDate } = req.query;
    
    let query = {};
    
    if (status) query.status = status;
    if (classId) query.class = classId;
    
    if (startDate || endDate) {
      query.startDate = {};
      if (startDate) query.startDate.$gte = new Date(startDate);
      if (endDate) query.startDate.$lte = new Date(endDate);
    }

    if (req.user.role === 'student') {
      const student = await Student.findOne({ user: req.user._id });
      if (student) {
        query.student = student._id;
      }
    }

    if (req.user.role === 'teacher') {
      const teacherClasses = await Class.find({ teacher: req.user._id });
      const classIds = teacherClasses.map(c => c._id);
      query.class = { $in: classIds };
    }

    const applications = await LeaveApplication.find(query)
      .populate('student', 'name studentId')
      .populate('class', 'name')
      .populate('teacher', 'name')
      .populate('operationLogs.operator', 'name role')
      .sort({ createdAt: -1 });

    res.json({ applications });
  } catch (error) {
    res.status(500).json({ message: '获取请假申请失败', error: error.message });
  }
});

router.get('/:id', authenticate, async (req, res) => {
  try {
    const application = await LeaveApplication.findById(req.params.id)
      .populate('student', 'name studentId gender phone email')
      .populate('class', 'name teacher')
      .populate('teacher', 'name')
      .populate('operationLogs.operator', 'name role');

    if (!application) {
      return res.status(404).json({ message: '请假申请不存在' });
    }

    if (req.user.role === 'student') {
      const student = await Student.findOne({ user: req.user._id });
      if (student && application.student._id.toString() !== student._id.toString()) {
        return res.status(403).json({ message: '您没有权限查看此申请' });
      }
    }

    if (req.user.role === 'teacher') {
      const classData = await Class.findById(application.class._id);
      if (classData && classData.teacher.toString() !== req.user._id.toString()) {
        return res.status(403).json({ message: '您没有权限查看此申请' });
      }
    }

    res.json({ application });
  } catch (error) {
    res.status(500).json({ message: '获取请假申请详情失败', error: error.message });
  }
});

router.put('/:id/approve', authenticate, authorize('teacher'), [
  body('comment').optional().trim(),
  logOperation('approval', '审批请假申请')
], async (req, res) => {
  try {
    const { comment } = req.body;

    const application = await LeaveApplication.findById(req.params.id);
    if (!application) {
      return res.status(404).json({ message: '请假申请不存在' });
    }

    if (application.status !== 'pending') {
      return res.status(400).json({ message: '此申请已被处理' });
    }

    const classData = await Class.findById(application.class);
    if (!classData || classData.teacher.toString() !== req.user._id.toString()) {
      return res.status(403).json({ message: '您没有权限审批此申请' });
    }

    application.status = 'approved';
    application.teacher = req.user._id;
    application.comment = comment;
    application.updatedAt = new Date();
    application.operationLogs.push({
      operator: req.user._id,
      action: '批准请假',
      details: comment || '批准请假申请'
    });

    await application.save();
    
    const leaveStart = new Date(application.startDate);
    const leaveEnd = new Date(application.endDate);
    leaveStart.setHours(0, 0, 0, 0);
    leaveEnd.setHours(23, 59, 59, 999);

    const result = await AttendanceRecord.updateMany(
      {
        student: application.student,
        class: application.class,
        date: { $gte: leaveStart, $lte: leaveEnd },
        status: { $in: ['pending', 'absent'] }
      },
      { 
        status: 'leave',
        leaveApplication: application._id
      }
    );

    await application.populate('student', 'name studentId');
    await application.populate('class', 'name');
    await application.populate('teacher', 'name');

    res.json({
      message: `请假申请已批准，${result.modifiedCount} 条考勤记录已更新为请假状态`,
      application
    });
  } catch (error) {
    res.status(500).json({ message: '审批请假申请失败', error: error.message });
  }
});

router.put('/:id/reject', authenticate, authorize('teacher'), [
  body('comment').notEmpty().withMessage('驳回原因不能为空'),
  logOperation('approval', '驳回请假申请')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { comment } = req.body;

    const application = await LeaveApplication.findById(req.params.id);
    if (!application) {
      return res.status(404).json({ message: '请假申请不存在' });
    }

    if (application.status !== 'pending') {
      return res.status(400).json({ message: '此申请已被处理' });
    }

    const classData = await Class.findById(application.class);
    if (!classData || classData.teacher.toString() !== req.user._id.toString()) {
      return res.status(403).json({ message: '您没有权限审批此申请' });
    }

    application.status = 'rejected';
    application.teacher = req.user._id;
    application.comment = comment;
    application.updatedAt = new Date();
    application.operationLogs.push({
      operator: req.user._id,
      action: '驳回请假',
      details: comment
    });

    await application.save();
    await application.populate('student', 'name studentId');
    await application.populate('class', 'name');
    await application.populate('teacher', 'name');

    res.json({
      message: '请假申请已驳回',
      application
    });
  } catch (error) {
    res.status(500).json({ message: '驳回请假申请失败', error: error.message });
  }
});

module.exports = router;
