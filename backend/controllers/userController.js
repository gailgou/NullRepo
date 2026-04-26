const User = require('../models/User');
const jwt = require('jsonwebtoken');
const { validationResult } = require('express-validator');

const generateToken = (userId) => {
  return jwt.sign(
    { userId },
    process.env.JWT_SECRET,
    { expiresIn: process.env.JWT_EXPIRES_IN || '7d' }
  );
};

const register = async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { username, password, name, email, phone, department, role } = req.body;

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
      name,
      email,
      phone,
      department,
      role: role || 'employee'
    });

    await user.save();

    const token = generateToken(user._id);

    const userResponse = user.toObject();
    delete userResponse.password;

    res.status(201).json({
      message: '注册成功',
      token,
      user: userResponse
    });
  } catch (error) {
    res.status(500).json({ 
      message: '注册失败', 
      error: error.message 
    });
  }
};

const login = async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { username, password } = req.body;

    const user = await User.findOne({ username });

    if (!user) {
      return res.status(401).json({ 
        message: '用户名或密码错误' 
      });
    }

    if (user.status !== 'active') {
      return res.status(403).json({ 
        message: '用户已被禁用，请联系管理员' 
      });
    }

    const isMatch = await user.comparePassword(password);

    if (!isMatch) {
      return res.status(401).json({ 
        message: '用户名或密码错误' 
      });
    }

    const token = generateToken(user._id);

    const userResponse = user.toObject();
    delete userResponse.password;

    res.json({
      message: '登录成功',
      token,
      user: userResponse
    });
  } catch (error) {
    res.status(500).json({ 
      message: '登录失败', 
      error: error.message 
    });
  }
};

const getProfile = async (req, res) => {
  try {
    const user = req.user;
    const userResponse = user.toObject ? user.toObject() : user;
    delete userResponse.password;

    res.json({
      user: userResponse
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取用户信息失败', 
      error: error.message 
    });
  }
};

const updateProfile = async (req, res) => {
  try {
    const { name, email, phone, department, avatar } = req.body;
    const userId = req.user._id;

    const updateData = {};
    if (name) updateData.name = name;
    if (email) updateData.email = email;
    if (phone) updateData.phone = phone;
    if (department) updateData.department = department;
    if (avatar) updateData.avatar = avatar;

    if (email) {
      const existingUser = await User.findOne({ 
        email, 
        _id: { $ne: userId } 
      });
      if (existingUser) {
        return res.status(400).json({ 
          message: '邮箱已被其他用户使用' 
        });
      }
    }

    const updatedUser = await User.findByIdAndUpdate(
      userId,
      updateData,
      { new: true, runValidators: true }
    ).select('-password');

    res.json({
      message: '更新成功',
      user: updatedUser
    });
  } catch (error) {
    res.status(500).json({ 
      message: '更新用户信息失败', 
      error: error.message 
    });
  }
};

const changePassword = async (req, res) => {
  try {
    const { oldPassword, newPassword } = req.body;
    const userId = req.user._id;

    if (!oldPassword || !newPassword) {
      return res.status(400).json({ 
        message: '请提供旧密码和新密码' 
      });
    }

    if (newPassword.length < 6) {
      return res.status(400).json({ 
        message: '新密码长度至少为6个字符' 
      });
    }

    const user = await User.findById(userId);
    
    if (!user) {
      return res.status(404).json({ 
        message: '用户不存在' 
      });
    }

    const isMatch = await user.comparePassword(oldPassword);
    
    if (!isMatch) {
      return res.status(401).json({ 
        message: '旧密码错误' 
      });
    }

    user.password = newPassword;
    await user.save();

    res.json({
      message: '密码修改成功'
    });
  } catch (error) {
    res.status(500).json({ 
      message: '修改密码失败', 
      error: error.message 
    });
  }
};

const getAllUsers = async (req, res) => {
  try {
    const { page = 1, limit = 10, status, role, search } = req.query;
    
    const query = {};
    if (status) query.status = status;
    if (role) query.role = role;
    if (search) {
      query.$or = [
        { username: { $regex: search, $options: 'i' } },
        { name: { $regex: search, $options: 'i' } },
        { email: { $regex: search, $options: 'i' } }
      ];
    }

    const options = {
      page: parseInt(page),
      limit: parseInt(limit),
      sort: { createdAt: -1 }
    };

    const users = await User.find(query)
      .select('-password')
      .sort(options.sort)
      .skip((options.page - 1) * options.limit)
      .limit(options.limit);

    const total = await User.countDocuments(query);

    res.json({
      users,
      pagination: {
        currentPage: options.page,
        totalPages: Math.ceil(total / options.limit),
        totalItems: total,
        itemsPerPage: options.limit
      }
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取用户列表失败', 
      error: error.message 
    });
  }
};

const updateUserStatus = async (req, res) => {
  try {
    const { id } = req.params;
    const { status } = req.body;

    if (!['active', 'inactive'].includes(status)) {
      return res.status(400).json({ 
        message: '无效的状态值' 
      });
    }

    const updatedUser = await User.findByIdAndUpdate(
      id,
      { status },
      { new: true }
    ).select('-password');

    if (!updatedUser) {
      return res.status(404).json({ 
        message: '用户不存在' 
      });
    }

    res.json({
      message: '用户状态更新成功',
      user: updatedUser
    });
  } catch (error) {
    res.status(500).json({ 
      message: '更新用户状态失败', 
      error: error.message 
    });
  }
};

module.exports = {
  register,
  login,
  getProfile,
  updateProfile,
  changePassword,
  getAllUsers,
  updateUserStatus
};
