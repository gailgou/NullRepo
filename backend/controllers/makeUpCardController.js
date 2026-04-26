const MakeUpCard = require('../models/MakeUpCard');
const Attendance = require('../models/Attendance');
const User = require('../models/User');

const getTodayDate = () => {
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  return today;
};

const createMakeUpCard = async (req, res) => {
  try {
    const userId = req.user._id;
    const { date, type, reason, proposedClockInTime, proposedClockOutTime } = req.body;

    if (!date || !type || !reason) {
      return res.status(400).json({ 
        message: '请填写必要的补卡信息' 
      });
    }

    if (!['clock_in', 'clock_out', 'both'].includes(type)) {
      return res.status(400).json({ 
        message: '无效的补卡类型' 
      });
    }

    const targetDate = new Date(date);
    targetDate.setHours(0, 0, 0, 0);

    const existingRequest = await MakeUpCard.findOne({
      userId,
      date: targetDate,
      type,
      status: 'pending'
    });

    if (existingRequest) {
      return res.status(400).json({ 
        message: '该日期已有相同类型的补卡申请待审批' 
      });
    }

    if (type === 'clock_in' || type === 'both') {
      if (!proposedClockInTime) {
        return res.status(400).json({ 
          message: '请提供申请的上班打卡时间' 
        });
      }
    }

    if (type === 'clock_out' || type === 'both') {
      if (!proposedClockOutTime) {
        return res.status(400).json({ 
          message: '请提供申请的下班打卡时间' 
        });
      }
    }

    const evidence = [];
    if (req.files && req.files.length > 0) {
      req.files.forEach(file => {
        evidence.push(`/uploads/${file.filename}`);
      });
    }

    const makeUpCard = new MakeUpCard({
      userId,
      date: targetDate,
      type,
      reason,
      evidence,
      proposedClockInTime: proposedClockInTime ? new Date(proposedClockInTime) : null,
      proposedClockOutTime: proposedClockOutTime ? new Date(proposedClockOutTime) : null,
      status: 'pending'
    });

    await makeUpCard.save();

    res.status(201).json({
      message: '补卡申请提交成功',
      makeUpCard
    });
  } catch (error) {
    res.status(500).json({ 
      message: '提交补卡申请失败', 
      error: error.message 
    });
  }
};

const getMyMakeUpCards = async (req, res) => {
  try {
    const userId = req.user._id;
    const { page = 1, limit = 10, status } = req.query;
    
    const query = { userId };
    if (status) {
      query.status = status;
    }

    const options = {
      page: parseInt(page),
      limit: parseInt(limit),
      sort: { createdAt: -1 }
    };

    const makeUpCards = await MakeUpCard.find(query)
      .sort(options.sort)
      .skip((options.page - 1) * options.limit)
      .limit(options.limit)
      .populate('approverId', 'name');

    const total = await MakeUpCard.countDocuments(query);

    res.json({
      makeUpCards,
      pagination: {
        currentPage: options.page,
        totalPages: Math.ceil(total / options.limit),
        totalItems: total,
        itemsPerPage: options.limit
      }
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取补卡申请列表失败', 
      error: error.message 
    });
  }
};

const getPendingMakeUpCards = async (req, res) => {
  try {
    const { page = 1, limit = 10 } = req.query;
    
    const query = { status: 'pending' };

    const options = {
      page: parseInt(page),
      limit: parseInt(limit),
      sort: { createdAt: 1 }
    };

    const makeUpCards = await MakeUpCard.find(query)
      .sort(options.sort)
      .skip((options.page - 1) * options.limit)
      .limit(options.limit)
      .populate('userId', 'name username department');

    const total = await MakeUpCard.countDocuments(query);

    res.json({
      makeUpCards,
      pagination: {
        currentPage: options.page,
        totalPages: Math.ceil(total / options.limit),
        totalItems: total,
        itemsPerPage: options.limit
      }
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取待审批补卡申请失败', 
      error: error.message 
    });
  }
};

const getAllMakeUpCards = async (req, res) => {
  try {
    const { page = 1, limit = 10, status, userId, startDate, endDate } = req.query;
    
    const query = {};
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
      sort: { createdAt: -1 }
    };

    const makeUpCards = await MakeUpCard.find(query)
      .sort(options.sort)
      .skip((options.page - 1) * options.limit)
      .limit(options.limit)
      .populate('userId', 'name username department')
      .populate('approverId', 'name');

    const total = await MakeUpCard.countDocuments(query);

    res.json({
      makeUpCards,
      pagination: {
        currentPage: options.page,
        totalPages: Math.ceil(total / options.limit),
        totalItems: total,
        itemsPerPage: options.limit
      }
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取补卡申请列表失败', 
      error: error.message 
    });
  }
};

const approveMakeUpCard = async (req, res) => {
  try {
    const approverId = req.user._id;
    const { id } = req.params;
    const { approvalComment } = req.body;

    const makeUpCard = await MakeUpCard.findById(id);

    if (!makeUpCard) {
      return res.status(404).json({ 
        message: '补卡申请不存在' 
      });
    }

    if (makeUpCard.status !== 'pending') {
      return res.status(400).json({ 
        message: '该补卡申请已处理，无法重复审批' 
      });
    }

    makeUpCard.status = 'approved';
    makeUpCard.approverId = approverId;
    makeUpCard.approvalComment = approvalComment || '';
    makeUpCard.approvalTime = new Date();

    const targetDate = new Date(makeUpCard.date);
    targetDate.setHours(0, 0, 0, 0);
    const nextDay = new Date(targetDate.getTime() + 24 * 60 * 60 * 1000);

    let attendance = await Attendance.findOne({
      userId: makeUpCard.userId,
      date: {
        $gte: targetDate,
        $lt: nextDay
      }
    });

    if (!attendance) {
      attendance = new Attendance({
        userId: makeUpCard.userId,
        date: targetDate,
        isMakeUpCard: true,
        makeUpCardId: makeUpCard._id
      });
    }

    if (makeUpCard.type === 'clock_in' || makeUpCard.type === 'both') {
      attendance.clockIn = makeUpCard.proposedClockInTime;
      attendance.isMakeUpCard = true;
    }

    if (makeUpCard.type === 'clock_out' || makeUpCard.type === 'both') {
      attendance.clockOut = makeUpCard.proposedClockOutTime;
      attendance.isMakeUpCard = true;
    }

    makeUpCard.makeUpCardId = attendance._id;

    if (attendance.clockIn && attendance.clockOut) {
      const workMinutes = (attendance.clockOut.getTime() - attendance.clockIn.getTime()) / (1000 * 60);
      attendance.workHours = Math.round((workMinutes / 60) * 100) / 100;
    }

    attendance.makeUpCardId = makeUpCard._id;
    attendance.isMakeUpCard = true;

    await attendance.save();
    await makeUpCard.save();

    res.json({
      message: '补卡申请审批通过，考勤数据已更新',
      makeUpCard,
      attendance
    });
  } catch (error) {
    res.status(500).json({ 
      message: '审批补卡申请失败', 
      error: error.message 
    });
  }
};

const rejectMakeUpCard = async (req, res) => {
  try {
    const approverId = req.user._id;
    const { id } = req.params;
    const { approvalComment } = req.body;

    if (!approvalComment) {
      return res.status(400).json({ 
        message: '请提供拒绝原因' 
      });
    }

    const makeUpCard = await MakeUpCard.findById(id);

    if (!makeUpCard) {
      return res.status(404).json({ 
        message: '补卡申请不存在' 
      });
    }

    if (makeUpCard.status !== 'pending') {
      return res.status(400).json({ 
        message: '该补卡申请已处理，无法重复审批' 
      });
    }

    makeUpCard.status = 'rejected';
    makeUpCard.approverId = approverId;
    makeUpCard.approvalComment = approvalComment;
    makeUpCard.approvalTime = new Date();

    await makeUpCard.save();

    res.json({
      message: '补卡申请已拒绝',
      makeUpCard
    });
  } catch (error) {
    res.status(500).json({ 
      message: '拒绝补卡申请失败', 
      error: error.message 
    });
  }
};

const getMakeUpCardById = async (req, res) => {
  try {
    const { id } = req.params;

    const makeUpCard = await MakeUpCard.findById(id)
      .populate('userId', 'name username department')
      .populate('approverId', 'name');

    if (!makeUpCard) {
      return res.status(404).json({ 
        message: '补卡申请不存在' 
      });
    }

    res.json({
      makeUpCard
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取补卡申请详情失败', 
      error: error.message 
    });
  }
};

module.exports = {
  createMakeUpCard,
  getMyMakeUpCards,
  getPendingMakeUpCards,
  getAllMakeUpCards,
  approveMakeUpCard,
  rejectMakeUpCard,
  getMakeUpCardById
};
