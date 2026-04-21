const express = require('express');
const Class = require('../models/Class');
const Student = require('../models/Student');
const AttendanceRecord = require('../models/AttendanceRecord');
const LeaveApplication = require('../models/LeaveApplication');
const { authenticate, authorize } = require('../middleware/auth');

const router = express.Router();

router.get('/class/:classId', authenticate, async (req, res) => {
  try {
    const { classId } = req.params;
    const { startDate, endDate } = req.query;

    const classData = await Class.findById(classId)
      .populate('students', 'name studentId');
    
    if (!classData) {
      return res.status(404).json({ message: '班级不存在' });
    }

    if (req.user.role === 'teacher' && classData.teacher.toString() !== req.user._id.toString()) {
      return res.status(403).json({ message: '您没有权限查看此班级统计' });
    }

    let dateQuery = {};
    if (startDate || endDate) {
      dateQuery.date = {};
      if (startDate) dateQuery.date.$gte = new Date(startDate);
      if (endDate) dateQuery.date.$lte = new Date(endDate);
    }

    const records = await AttendanceRecord.find({
      class: classId,
      ...dateQuery
    }).populate('student', 'name studentId');

    const totalDays = [...new Set(records.map(r => new Date(r.date).toDateString()))].length;
    const totalStudents = classData.students.length;

    const stats = {
      class: {
        id: classData._id,
        name: classData.name,
        totalStudents,
        totalDays
      },
      summary: {
        total: records.length,
        normal: records.filter(r => r.status === 'normal').length,
        late: records.filter(r => r.status === 'late').length,
        early_leave: records.filter(r => r.status === 'early_leave').length,
        absent: records.filter(r => r.status === 'absent').length,
        leave: records.filter(r => r.status === 'leave').length
      },
      attendanceRate: 0,
      studentStats: []
    };

    if (records.length > 0) {
      const presentRecords = records.filter(r => 
        r.status === 'normal' || r.status === 'late' || r.status === 'early_leave'
      );
      stats.attendanceRate = ((presentRecords.length / records.length) * 100).toFixed(2);
    }

    const studentStatsMap = new Map();
    classData.students.forEach(student => {
      studentStatsMap.set(student._id.toString(), {
        student: {
          id: student._id,
          name: student.name,
          studentId: student.studentId
        },
        total: 0,
        normal: 0,
        late: 0,
        early_leave: 0,
        absent: 0,
        leave: 0,
        attendanceRate: 0
      });
    });

    records.forEach(record => {
      const studentId = record.student._id.toString();
      const stat = studentStatsMap.get(studentId);
      if (stat) {
        stat.total++;
        stat[record.status]++;
      }
    });

    stats.studentStats = Array.from(studentStatsMap.values()).map(stat => {
      if (stat.total > 0) {
        const present = stat.normal + stat.late + stat.early_leave;
        stat.attendanceRate = ((present / stat.total) * 100).toFixed(2);
      }
      return stat;
    });

    res.json({ statistics: stats });
  } catch (error) {
    res.status(500).json({ message: '获取班级统计失败', error: error.message });
  }
});

router.get('/student/:studentId', authenticate, async (req, res) => {
  try {
    const { studentId } = req.params;
    const { startDate, endDate, classId } = req.query;

    const student = await Student.findById(studentId)
      .populate('class', 'name');
    
    if (!student) {
      return res.status(404).json({ message: '学生不存在' });
    }

    if (req.user.role === 'student') {
      const currentStudent = await Student.findOne({ user: req.user._id });
      if (!currentStudent || currentStudent._id.toString() !== student._id.toString()) {
        return res.status(403).json({ message: '您没有权限查看此学生统计' });
      }
    }

    let query = { student: studentId };
    if (classId) query.class = classId;
    if (startDate || endDate) {
      query.date = {};
      if (startDate) query.date.$gte = new Date(startDate);
      if (endDate) query.date.$lte = new Date(endDate);
    }

    const records = await AttendanceRecord.find(query)
      .populate('class', 'name')
      .sort({ date: -1 });

    const totalDays = [...new Set(records.map(r => new Date(r.date).toDateString()))].length;

    const stats = {
      student: {
        id: student._id,
        name: student.name,
        studentId: student.studentId,
        class: student.class
      },
      totalDays,
      summary: {
        total: records.length,
        normal: records.filter(r => r.status === 'normal').length,
        late: records.filter(r => r.status === 'late').length,
        early_leave: records.filter(r => r.status === 'early_leave').length,
        absent: records.filter(r => r.status === 'absent').length,
        leave: records.filter(r => r.status === 'leave').length
      },
      attendanceRate: 0,
      records: records.map(r => ({
        id: r._id,
        date: r.date,
        class: r.class,
        status: r.status,
        checkInTime: r.checkInTime,
        checkOutTime: r.checkOutTime,
        remarks: r.remarks
      }))
    };

    if (records.length > 0) {
      const presentRecords = records.filter(r => 
        r.status === 'normal' || r.status === 'late' || r.status === 'early_leave'
      );
      stats.attendanceRate = ((presentRecords.length / records.length) * 100).toFixed(2);
    }

    res.json({ statistics: stats });
  } catch (error) {
    res.status(500).json({ message: '获取学生统计失败', error: error.message });
  }
});

router.get('/dashboard', authenticate, async (req, res) => {
  try {
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const tomorrow = new Date(today);
    tomorrow.setDate(tomorrow.getDate() + 1);

    let stats = {
      user: {
        id: req.user._id,
        name: req.user.name,
        role: req.user.role
      },
      today: {}
    };

    if (req.user.role === 'teacher') {
      const teacherClasses = await Class.find({ teacher: req.user._id });
      const classIds = teacherClasses.map(c => c._id);

      const todayRecords = await AttendanceRecord.find({
        class: { $in: classIds },
        date: { $gte: today, $lt: tomorrow }
      });

      const pendingLeaves = await LeaveApplication.find({
        class: { $in: classIds },
        status: 'pending'
      }).countDocuments();

      const totalStudents = await Student.find({
        class: { $in: classIds }
      }).countDocuments();

      stats.classes = teacherClasses.length;
      stats.totalStudents = totalStudents;
      stats.pendingLeaves = pendingLeaves;
      stats.today = {
        total: todayRecords.length,
        normal: todayRecords.filter(r => r.status === 'normal').length,
        late: todayRecords.filter(r => r.status === 'late').length,
        early_leave: todayRecords.filter(r => r.status === 'early_leave').length,
        absent: todayRecords.filter(r => r.status === 'absent').length,
        leave: todayRecords.filter(r => r.status === 'leave').length
      };
    } else {
      const student = await Student.findOne({ user: req.user._id });
      if (student) {
        const myRecords = await AttendanceRecord.find({
          student: student._id
        });

        const todayRecords = myRecords.filter(r => {
          const recordDate = new Date(r.date);
          recordDate.setHours(0, 0, 0, 0);
          return recordDate.getTime() === today.getTime();
        });

        const myLeaves = await LeaveApplication.find({
          student: student._id
        }).countDocuments();

        const pendingLeaves = await LeaveApplication.find({
          student: student._id,
          status: 'pending'
        }).countDocuments();

        stats.myRecords = myRecords.length;
        stats.myLeaves = myLeaves;
        stats.pendingLeaves = pendingLeaves;
        stats.attendanceRate = 0;

        if (myRecords.length > 0) {
          const presentRecords = myRecords.filter(r => 
            r.status === 'normal' || r.status === 'late' || r.status === 'early_leave'
          );
          stats.attendanceRate = ((presentRecords.length / myRecords.length) * 100).toFixed(2);
        }

        stats.today = {
          hasRecord: todayRecords.length > 0,
          status: todayRecords.length > 0 ? todayRecords[0].status : null,
          checkInTime: todayRecords.length > 0 ? todayRecords[0].checkInTime : null,
          checkOutTime: todayRecords.length > 0 ? todayRecords[0].checkOutTime : null
        };
      }
    }

    res.json({ dashboard: stats });
  } catch (error) {
    res.status(500).json({ message: '获取仪表板数据失败', error: error.message });
  }
});

module.exports = router;
