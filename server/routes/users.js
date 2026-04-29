const express = require('express');
const { body, validationResult } = require('express-validator');
const jwt = require('jsonwebtoken');
const { auth, authorize } = require('../middleware/auth');
const User = require('../models/User');
const Organization = require('../models/Organization');
const ServiceHours = require('../models/ServiceHours');
const ActivityRegistration = require('../models/ActivityRegistration');

const router = express.Router();

const generateToken = (userId) => {
  return jwt.sign({ userId }, process.env.JWT_SECRET, {
    expiresIn: process.env.JWT_EXPIRE
  });
};

router.post('/register', [
  body('username').notEmpty().withMessage('用户名不能为空'),
  body('password').isLength({ min: 6 }).withMessage('密码至少6个字符'),
  body('email').isEmail().withMessage('请输入有效的邮箱'),
  body('role').isIn(['volunteer', 'organization']).withMessage('无效的角色类型')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { username, password, email, phone, realName, role } = req.body;

    const existingUser = await User.findOne({ 
      $or: [{ username }, { email }] 
    });

    if (existingUser) {
      return res.status(400).json({ 
        message: '用户名或邮箱已存在' 
      });
    }

    const user = new User({
      username,
      password,
      email,
      phone,
      realName,
      role
    });

    await user.save();

    const userResponse = user.toObject();
    delete userResponse.password;

    const token = generateToken(user._id);

    res.status(201).json({
      message: '注册成功',
      token,
      user: userResponse
    });
  } catch (error) {
    console.error('注册错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.post('/login', [
  body('username').notEmpty().withMessage('用户名不能为空'),
  body('password').notEmpty().withMessage('密码不能为空')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { username, password } = req.body;

    const user = await User.findOne({ username });
    if (!user) {
      return res.status(400).json({ message: '用户名或密码错误' });
    }

    const isMatch = await user.comparePassword(password);
    if (!isMatch) {
      return res.status(400).json({ message: '用户名或密码错误' });
    }

    if (user.status === 'inactive') {
      return res.status(403).json({ message: '账户已被禁用' });
    }

    let organization = null;
    if (user.role === 'organization' && user.organization) {
      organization = await Organization.findById(user.organization);
    }

    const userResponse = user.toObject();
    delete userResponse.password;

    const token = generateToken(user._id);

    res.json({
      message: '登录成功',
      token,
      user: userResponse,
      organization
    });
  } catch (error) {
    console.error('登录错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/profile', auth, async (req, res) => {
  try {
    const user = await User.findById(req.user._id).select('-password');
    
    let organization = null;
    if (user.role === 'organization' && user.organization) {
      organization = await Organization.findById(user.organization);
    }

    let stats = {};
    if (user.role === 'volunteer') {
      const totalHours = await ServiceHours.aggregate([
        { $match: { volunteer: user._id, status: 'approved' } },
        { $group: { _id: null, total: { $sum: '$hours' } } }
      ]);
      
      const activityCount = await ActivityRegistration.countDocuments({
        volunteer: user._id,
        status: { $in: ['approved', 'attended', 'completed'] }
      });

      stats = {
        totalHours: totalHours[0]?.total || 0,
        activityCount
      };
    }

    res.json({ user, organization, stats });
  } catch (error) {
    console.error('获取用户信息错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.put('/profile', auth, async (req, res) => {
  try {
    const { realName, phone, email, address, skills, avatar } = req.body;
    
    const existingUser = await User.findOne({ 
      email, 
      _id: { $ne: req.user._id } 
    });

    if (existingUser) {
      return res.status(400).json({ message: '邮箱已被使用' });
    }

    const updatedUser = await User.findByIdAndUpdate(
      req.user._id,
      { realName, phone, email, address, skills, avatar },
      { new: true }
    ).select('-password');

    res.json({ message: '更新成功', user: updatedUser });
  } catch (error) {
    console.error('更新用户信息错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.put('/password', auth, [
  body('oldPassword').notEmpty().withMessage('请输入当前密码'),
  body('newPassword').isLength({ min: 6 }).withMessage('新密码至少6个字符')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { oldPassword, newPassword } = req.body;
    
    const user = await User.findById(req.user._id);
    
    const isMatch = await user.comparePassword(oldPassword);
    if (!isMatch) {
      return res.status(400).json({ message: '当前密码错误' });
    }

    user.password = newPassword;
    await user.save();

    res.json({ message: '密码修改成功' });
  } catch (error) {
    console.error('修改密码错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/list', auth, authorize('admin'), async (req, res) => {
  try {
    const { page = 1, limit = 10, role, status, search } = req.query;
    
    const query = {};
    if (role) query.role = role;
    if (status) query.status = status;
    if (search) {
      query.$or = [
        { username: { $regex: search, $options: 'i' } },
        { realName: { $regex: search, $options: 'i' } },
        { email: { $regex: search, $options: 'i' } }
      ];
    }

    const users = await User.find(query)
      .select('-password')
      .sort({ createdAt: -1 })
      .limit(limit * 1)
      .skip((page - 1) * limit);

    const total = await User.countDocuments(query);

    res.json({
      users,
      total,
      page: parseInt(page),
      pages: Math.ceil(total / limit)
    });
  } catch (error) {
    console.error('获取用户列表错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.put('/:id/status', auth, authorize('admin'), async (req, res) => {
  try {
    const { status } = req.body;
    const { id } = req.params;

    const user = await User.findById(id);
    if (!user) {
      return res.status(404).json({ message: '用户不存在' });
    }

    if (user.role === 'admin') {
      return res.status(403).json({ message: '不能修改管理员状态' });
    }

    user.status = status;
    await user.save();

    const userResponse = user.toObject();
    delete userResponse.password;

    res.json({ message: '状态更新成功', user: userResponse });
  } catch (error) {
    console.error('更新用户状态错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

module.exports = router;
