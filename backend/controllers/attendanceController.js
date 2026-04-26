const Attendance = require('../models/Attendance');
const Location = require('../models/Location');
const AttendanceRule = require('../models/AttendanceRule');
const { isWithinRadius, getClosestLocation } = require('../utils/distance');

const getDefaultRule = async () => {
  return await AttendanceRule.findOne({ isDefault: true, isActive: true }) || 
         await AttendanceRule.findOne({ isActive: true });
};

const parseTime = (timeStr) => {
  const [hours, minutes] = timeStr.split(':').map(Number);
  return { hours, minutes };
};

const getTimeDiffInMinutes = (date1, date2) => {
  return Math.abs(date1.getTime() - date2.getTime()) / (1000 * 60);
};

const getTodayDate = () => {
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  return today;
};

const clockIn = async (req, res) => {
  try {
    const userId = req.user._id;
    const { latitude, longitude, address, device } = req.body;

    if (!latitude || !longitude) {
      return res.status(400).json({ 
        message: '请提供位置信息' 
      });
    }

    const locations = await Location.find({ isActive: true });
    if (locations.length === 0) {
      return res.status(400).json({ 
        message: '系统未配置打卡地点，请联系管理员' 
      });
    }

    const closestLocation = getClosestLocation(latitude, longitude, locations);
    
    if (!closestLocation || 
        closestLocation.distance > closestLocation.radius) {
      return res.status(403).json({ 
        message: '当前位置不在打卡范围内',
        closestLocation: closestLocation || null,
        userLocation: { latitude, longitude, address }
      });
    }

    const today = getTodayDate();
    const attendance = await Attendance.findOne({
      userId,
      date: {
        $gte: today,
        $lt: new Date(today.getTime() + 24 * 60 * 60 * 1000)
      }
    });

    if (attendance && attendance.clockIn) {
      return res.status(400).json({ 
        message: '您今天已经打过上班卡了' 
      });
    }

    const rule = await getDefaultRule();
    const now = new Date();
    
    let status = 'present';
    if (rule) {
      const { hours: startHours, minutes: startMinutes } = parseTime(rule.morningShiftStart);
      const expectedClockIn = new Date();
      expectedClockIn.setHours(startHours, startMinutes, 0, 0);
      
      const minutesLate = getTimeDiffInMinutes(now, expectedClockIn);
      
      if (now > expectedClockIn && minutesLate > rule.lateThreshold) {
        status = minutesLate > rule.absentThreshold ? 'absent' : 'late';
      }
    }

    const clockInLocation = {
      latitude,
      longitude,
      address: address || ''
    };

    let updatedAttendance;
    if (attendance) {
      updatedAttendance = await Attendance.findByIdAndUpdate(
        attendance._id,
        {
          clockIn: now,
          clockInLocation,
          clockInDevice: device,
          status
        },
        { new: true }
      );
    } else {
      updatedAttendance = new Attendance({
        userId,
        date: today,
        clockIn: now,
        clockInLocation,
        clockInDevice: device,
        status
      });
      await updatedAttendance.save();
    }

    res.json({
      message: '上班打卡成功',
      attendance: updatedAttendance,
      location: {
        ...closestLocation,
        userLocation: clockInLocation
      }
    });
  } catch (error) {
    res.status(500).json({ 
      message: '上班打卡失败', 
      error: error.message 
    });
  }
};

const clockOut = async (req, res) => {
  try {
    const userId = req.user._id;
    const { latitude, longitude, address, device } = req.body;

    if (!latitude || !longitude) {
      return res.status(400).json({ 
        message: '请提供位置信息' 
      });
    }

    const locations = await Location.find({ isActive: true });
    if (locations.length === 0) {
      return res.status(400).json({ 
        message: '系统未配置打卡地点，请联系管理员' 
      });
    }

    const closestLocation = getClosestLocation(latitude, longitude, locations);
    
    if (!closestLocation || 
        closestLocation.distance > closestLocation.radius) {
      return res.status(403).json({ 
        message: '当前位置不在打卡范围内',
        closestLocation: closestLocation || null,
        userLocation: { latitude, longitude, address }
      });
    }

    const today = getTodayDate();
    const attendance = await Attendance.findOne({
      userId,
      date: {
        $gte: today,
        $lt: new Date(today.getTime() + 24 * 60 * 60 * 1000)
      }
    });

    if (!attendance || !attendance.clockIn) {
      return res.status(400).json({ 
        message: '您今天还没有打上班卡，无法打下班卡' 
      });
    }

    if (attendance.clockOut) {
      return res.status(400).json({ 
        message: '您今天已经打过下班卡了' 
      });
    }

    const rule = await getDefaultRule();
    const now = new Date();
    
    let status = attendance.status;
    if (rule) {
      const { hours: endHours, minutes: endMinutes } = parseTime(rule.afternoonShiftEnd);
      const expectedClockOut = new Date();
      expectedClockOut.setHours(endHours, endMinutes, 0, 0);
      
      const minutesEarly = getTimeDiffInMinutes(now, expectedClockOut);
      
      if (now < expectedClockOut && minutesEarly > rule.earlyLeaveThreshold) {
        status = status === 'late' ? 'absent' : 'early_leave';
      }
    }

    const clockOutLocation = {
      latitude,
      longitude,
      address: address || ''
    };

    let workHours = 0;
    if (attendance.clockIn) {
      workHours = getTimeDiffInMinutes(now, attendance.clockIn) / 60;
    }

    const updatedAttendance = await Attendance.findByIdAndUpdate(
      attendance._id,
      {
        clockOut: now,
        clockOutLocation,
        clockOutDevice: device,
        status,
        workHours: Math.round(workHours * 100) / 100
      },
      { new: true }
    );

    res.json({
      message: '下班打卡成功',
      attendance: updatedAttendance,
      location: {
        ...closestLocation,
        userLocation: clockOutLocation
      }
    });
  } catch (error) {
    res.status(500).json({ 
      message: '下班打卡失败', 
      error: error.message 
    });
  }
};

const getTodayAttendance = async (req, res) => {
  try {
    const userId = req.user._id;
    const today = getTodayDate();

    const attendance = await Attendance.findOne({
      userId,
      date: {
        $gte: today,
        $lt: new Date(today.getTime() + 24 * 60 * 60 * 1000)
      }
    });

    const rule = await getDefaultRule();
    const locations = await Location.find({ isActive: true });

    res.json({
      attendance,
      rule,
      locations
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取今日考勤失败', 
      error: error.message 
    });
  }
};

const getAttendanceHistory = async (req, res) => {
  try {
    const userId = req.user._id;
    const { page = 1, limit = 30, startDate, endDate } = req.query;
    
    const query = { userId };
    
    if (startDate || endDate) {
      query.date = {};
      if (startDate) {
        query.date.$gte = new Date(startDate);
      }
      if (endDate) {
        const end = new Date(endDate);
        end.setHours(23, 59, 59, 999);
        query.date.$lte = end;
      }
    }

    const options = {
      page: parseInt(page),
      limit: parseInt(limit),
      sort: { date: -1 }
    };

    const attendances = await Attendance.find(query)
      .sort(options.sort)
      .skip((options.page - 1) * options.limit)
      .limit(options.limit);

    const total = await Attendance.countDocuments(query);

    res.json({
      attendances,
      pagination: {
        currentPage: options.page,
        totalPages: Math.ceil(total / options.limit),
        totalItems: total,
        itemsPerPage: options.limit
      }
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取考勤历史失败', 
      error: error.message 
    });
  }
};

const getAllAttendances = async (req, res) => {
  try {
    const { page = 1, limit = 30, startDate, endDate, status, userId, search } = req.query;
    
    let query = {};
    
    if (status) {
      query.status = status;
    }
    
    if (userId) {
      query.userId = userId;
    }
    
    if (startDate || endDate) {
      query.date = {};
      if (startDate) {
        query.date.$gte = new Date(startDate);
      }
      if (endDate) {
        const end = new Date(endDate);
        end.setHours(23, 59, 59, 999);
        query.date.$lte = end;
      }
    }

    const options = {
      page: parseInt(page),
      limit: parseInt(limit),
      sort: { date: -1, userId: 1 }
    };

    let attendancesQuery = Attendance.find(query)
      .populate('userId', 'name username department')
      .sort(options.sort)
      .skip((options.page - 1) * options.limit)
      .limit(options.limit);

    if (search) {
      const users = await Attendance.aggregate([
        {
          $lookup: {
            from: 'users',
            localField: 'userId',
            foreignField: '_id',
            as: 'user'
          }
        },
        {
          $match: {
            $or: [
              { 'user.name': { $regex: search, $options: 'i' } },
              { 'user.username': { $regex: search, $options: 'i' } },
              { 'user.department': { $regex: search, $options: 'i' } }
            ]
          }
        },
        {
          $project: { _id: 1 }
        }
      ]);
      
      const userIds = users.map(u => u._id);
      query._id = { $in: userIds };
    }

    const attendances = await attendancesQuery;
    const total = await Attendance.countDocuments(query);

    res.json({
      attendances,
      pagination: {
        currentPage: options.page,
        totalPages: Math.ceil(total / options.limit),
        totalItems: total,
        itemsPerPage: options.limit
      }
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取考勤列表失败', 
      error: error.message 
    });
  }
};

module.exports = {
  clockIn,
  clockOut,
  getTodayAttendance,
  getAttendanceHistory,
  getAllAttendances
};
