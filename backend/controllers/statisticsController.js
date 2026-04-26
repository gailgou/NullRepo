const Attendance = require('../models/Attendance');
const AttendanceRule = require('../models/AttendanceRule');
const User = require('../models/User');

const getTodayDate = () => {
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  return today;
};

const getDateRange = (year, month) => {
  const startDate = new Date(year, month - 1, 1);
  const endDate = new Date(year, month, 0, 23, 59, 59, 999);
  return { startDate, endDate };
};

const getDailyStatistics = async (req, res) => {
  try {
    const { date } = req.query;
    
    let targetDate;
    if (date) {
      targetDate = new Date(date);
    } else {
      targetDate = getTodayDate();
    }
    
    targetDate.setHours(0, 0, 0, 0);
    const nextDay = new Date(targetDate.getTime() + 24 * 60 * 60 * 1000);

    const attendances = await Attendance.find({
      date: {
        $gte: targetDate,
        $lt: nextDay
      }
    }).populate('userId', 'name username department');

    const totalEmployees = await User.countDocuments({ status: 'active' });
    
    const statistics = {
      date: targetDate,
      totalEmployees,
      present: 0,
      late: 0,
      earlyLeave: 0,
      absent: 0,
      halfDay: 0,
      notClockIn: 0,
      notClockOut: 0,
      attendanceRate: 0,
      details: []
    };

    const clockedInEmployees = new Set();
    
    attendances.forEach(attendance => {
      if (attendance.userId) {
        clockedInEmployees.add(attendance.userId._id.toString());
      }
      
      switch (attendance.status) {
        case 'present':
          statistics.present++;
          break;
        case 'late':
          statistics.late++;
          break;
        case 'early_leave':
          statistics.earlyLeave++;
          break;
        case 'absent':
          statistics.absent++;
          break;
        case 'half_day':
          statistics.halfDay++;
          break;
      }

      if (!attendance.clockIn) {
        statistics.notClockIn++;
      }
      if (!attendance.clockOut) {
        statistics.notClockOut++;
      }

      if (attendance.userId) {
        statistics.details.push({
          userId: attendance.userId._id,
          name: attendance.userId.name,
          username: attendance.userId.username,
          department: attendance.userId.department,
          clockIn: attendance.clockIn,
          clockOut: attendance.clockOut,
          status: attendance.status,
          workHours: attendance.workHours,
          isMakeUpCard: attendance.isMakeUpCard
        });
      }
    });

    const clockedCount = clockedInEmployees.size;
    statistics.attendanceRate = totalEmployees > 0 ? 
      Math.round((clockedCount / totalEmployees) * 100) : 0;

    res.json({
      statistics
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取每日统计失败', 
      error: error.message 
    });
  }
};

const getMonthlyStatistics = async (req, res) => {
  try {
    const { year, month, userId } = req.query;
    
    const currentDate = new Date();
    const targetYear = year ? parseInt(year) : currentDate.getFullYear();
    const targetMonth = month ? parseInt(month) : currentDate.getMonth() + 1;

    const { startDate, endDate } = getDateRange(targetYear, targetMonth);

    let query = {
      date: {
        $gte: startDate,
        $lte: endDate
      }
    };

    if (userId) {
      query.userId = userId;
    }

    const attendances = await Attendance.find(query)
      .populate('userId', 'name username department')
      .sort({ date: 1, userId: 1 });

    const employeeStats = {};
    const dailyStats = {};

    const dateCursor = new Date(startDate);
    while (dateCursor <= endDate) {
      const dateKey = dateCursor.toISOString().split('T')[0];
      dailyStats[dateKey] = {
        date: new Date(dateCursor),
        present: 0,
        late: 0,
        earlyLeave: 0,
        absent: 0,
        halfDay: 0
      };
      dateCursor.setDate(dateCursor.getDate() + 1);
    }

    attendances.forEach(attendance => {
      const dateKey = attendance.date.toISOString().split('T')[0];
      const userIdStr = attendance.userId?._id?.toString();

      if (userIdStr) {
        if (!employeeStats[userIdStr]) {
          employeeStats[userIdStr] = {
            userId: attendance.userId._id,
            name: attendance.userId.name,
            username: attendance.userId.username,
            department: attendance.userId.department,
            present: 0,
            late: 0,
            earlyLeave: 0,
            absent: 0,
            halfDay: 0,
            totalWorkHours: 0
          };
        }

        const stats = employeeStats[userIdStr];
        stats.totalWorkHours += attendance.workHours || 0;

        switch (attendance.status) {
          case 'present':
            stats.present++;
            break;
          case 'late':
            stats.late++;
            break;
          case 'early_leave':
            stats.earlyLeave++;
            break;
          case 'absent':
            stats.absent++;
            break;
          case 'half_day':
            stats.halfDay++;
            break;
        }
      }

      if (dailyStats[dateKey]) {
        switch (attendance.status) {
          case 'present':
            dailyStats[dateKey].present++;
            break;
          case 'late':
            dailyStats[dateKey].late++;
            break;
          case 'early_leave':
            dailyStats[dateKey].earlyLeave++;
            break;
          case 'absent':
            dailyStats[dateKey].absent++;
            break;
          case 'half_day':
            dailyStats[dateKey].halfDay++;
            break;
        }
      }
    });

    const statistics = {
      year: targetYear,
      month: targetMonth,
      summary: {
        totalEmployees: Object.keys(employeeStats).length,
        totalPresentDays: Object.values(employeeStats).reduce((sum, s) => sum + s.present, 0),
        totalLateDays: Object.values(employeeStats).reduce((sum, s) => sum + s.late, 0),
        totalEarlyLeaveDays: Object.values(employeeStats).reduce((sum, s) => sum + s.earlyLeave, 0),
        totalAbsentDays: Object.values(employeeStats).reduce((sum, s) => sum + s.absent, 0),
        totalHalfDays: Object.values(employeeStats).reduce((sum, s) => sum + s.halfDay, 0)
      },
      employeeStatistics: Object.values(employeeStats),
      dailyStatistics: Object.values(dailyStats)
    };

    res.json({
      statistics
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取月度统计失败', 
      error: error.message 
    });
  }
};

const getPersonalStatistics = async (req, res) => {
  try {
    const userId = req.user._id;
    const { year, month } = req.query;
    
    const currentDate = new Date();
    const targetYear = year ? parseInt(year) : currentDate.getFullYear();
    const targetMonth = month ? parseInt(month) : currentDate.getMonth() + 1;

    const { startDate, endDate } = getDateRange(targetYear, targetMonth);

    const attendances = await Attendance.find({
      userId,
      date: {
        $gte: startDate,
        $lte: endDate
      }
    }).sort({ date: 1 });

    const statistics = {
      userId,
      year: targetYear,
      month: targetMonth,
      present: 0,
      late: 0,
      earlyLeave: 0,
      absent: 0,
      halfDay: 0,
      totalWorkHours: 0,
      details: []
    };

    attendances.forEach(attendance => {
      statistics.totalWorkHours += attendance.workHours || 0;

      switch (attendance.status) {
        case 'present':
          statistics.present++;
          break;
        case 'late':
          statistics.late++;
          break;
        case 'early_leave':
          statistics.earlyLeave++;
          break;
        case 'absent':
          statistics.absent++;
          break;
        case 'half_day':
          statistics.halfDay++;
          break;
      }

      statistics.details.push({
        date: attendance.date,
        clockIn: attendance.clockIn,
        clockOut: attendance.clockOut,
        status: attendance.status,
        workHours: attendance.workHours,
        isMakeUpCard: attendance.isMakeUpCard
      });
    });

    res.json({
      statistics
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取个人统计失败', 
      error: error.message 
    });
  }
};

module.exports = {
  getDailyStatistics,
  getMonthlyStatistics,
  getPersonalStatistics
};
