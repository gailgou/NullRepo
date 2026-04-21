const express = require('express');
const OperationLog = require('../models/OperationLog');
const { authenticate, authorize } = require('../middleware/auth');

const router = express.Router();

router.get('/', authenticate, async (req, res) => {
  try {
    const { category, action, startDate, endDate, page = 1, limit = 20 } = req.query;
    
    let query = {};
    
    if (req.user.role === 'student') {
      query.user = req.user._id;
    }
    
    if (category) query.category = category;
    if (action) query.action = { $regex: action, $options: 'i' };
    
    if (startDate || endDate) {
      query.createdAt = {};
      if (startDate) query.createdAt.$gte = new Date(startDate);
      if (endDate) query.createdAt.$lte = new Date(endDate);
    }

    const options = {
      page: parseInt(page),
      limit: parseInt(limit),
      sort: { createdAt: -1 },
      populate: {
        path: 'user',
        select: 'name role'
      }
    };

    const logs = await OperationLog.find(query)
      .populate('user', 'name role')
      .sort({ createdAt: -1 })
      .skip((options.page - 1) * options.limit)
      .limit(options.limit);

    const total = await OperationLog.countDocuments(query);

    res.json({
      logs,
      pagination: {
        currentPage: options.page,
        totalPages: Math.ceil(total / options.limit),
        totalItems: total,
        itemsPerPage: options.limit
      }
    });
  } catch (error) {
    res.status(500).json({ message: '获取操作日志失败', error: error.message });
  }
});

router.get('/categories', authenticate, async (req, res) => {
  try {
    const categories = await OperationLog.distinct('category');
    res.json({ categories });
  } catch (error) {
    res.status(500).json({ message: '获取日志分类失败', error: error.message });
  }
});

router.get('/my-logs', authenticate, async (req, res) => {
  try {
    const { category, action, startDate, endDate, page = 1, limit = 20 } = req.query;
    
    let query = { user: req.user._id };
    
    if (category) query.category = category;
    if (action) query.action = { $regex: action, $options: 'i' };
    
    if (startDate || endDate) {
      query.createdAt = {};
      if (startDate) query.createdAt.$gte = new Date(startDate);
      if (endDate) query.createdAt.$lte = new Date(endDate);
    }

    const logs = await OperationLog.find(query)
      .populate('user', 'name role')
      .sort({ createdAt: -1 })
      .skip((parseInt(page) - 1) * parseInt(limit))
      .limit(parseInt(limit));

    const total = await OperationLog.countDocuments(query);

    res.json({
      logs,
      pagination: {
        currentPage: parseInt(page),
        totalPages: Math.ceil(total / parseInt(limit)),
        totalItems: total,
        itemsPerPage: parseInt(limit)
      }
    });
  } catch (error) {
    res.status(500).json({ message: '获取个人日志失败', error: error.message });
  }
});

module.exports = router;
