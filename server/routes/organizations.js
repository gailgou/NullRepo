const express = require('express');
const { body, validationResult } = require('express-validator');
const { auth, authorize } = require('../middleware/auth');
const Organization = require('../models/Organization');
const User = require('../models/User');
const Activity = require('../models/Activity');
const Donation = require('../models/Donation');
const Announcement = require('../models/Announcement');

const router = express.Router();

router.post('/register', auth, async (req, res) => {
  try {
    const {
      name,
      description,
      contactPerson,
      contactPhone,
      contactEmail,
      address,
      website,
      certification,
      logo
    } = req.body;

    if (req.user.role !== 'organization') {
      return res.status(403).json({ 
        message: '只有组织用户才能注册公益组织' 
      });
    }

    const existingOrg = await Organization.findOne({ name });
    if (existingOrg) {
      return res.status(400).json({ message: '组织名称已存在' });
    }

    const existingUserOrg = await Organization.findOne({ admin: req.user._id });
    if (existingUserOrg) {
      return res.status(400).json({ message: '您已注册过公益组织' });
    }

    const organization = new Organization({
      name,
      description,
      contactPerson,
      contactPhone,
      contactEmail,
      address,
      website,
      certification,
      logo,
      admin: req.user._id
    });

    await organization.save();

    await User.findByIdAndUpdate(
      req.user._id,
      { organization: organization._id }
    );

    res.status(201).json({
      message: '公益组织注册成功，请等待管理员审核',
      organization
    });
  } catch (error) {
    console.error('组织注册错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/my', auth, async (req, res) => {
  try {
    if (req.user.role !== 'organization') {
      return res.status(403).json({ message: '只有组织用户才能访问此接口' });
    }

    const organization = await Organization.findOne({ admin: req.user._id });
    if (!organization) {
      return res.status(404).json({ message: '您还未注册公益组织' });
    }

    const activityCount = await Activity.countDocuments({ 
      organization: organization._id 
    });
    
    const donationCount = await Donation.countDocuments({ 
      organization: organization._id 
    });

    res.json({
      organization,
      stats: {
        activityCount,
        donationCount
      }
    });
  } catch (error) {
    console.error('获取组织信息错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.put('/my', auth, async (req, res) => {
  try {
    if (req.user.role !== 'organization') {
      return res.status(403).json({ message: '只有组织用户才能访问此接口' });
    }

    const organization = await Organization.findOne({ admin: req.user._id });
    if (!organization) {
      return res.status(404).json({ message: '您还未注册公益组织' });
    }

    const {
      description,
      contactPerson,
      contactPhone,
      contactEmail,
      address,
      website,
      certification,
      logo
    } = req.body;

    Object.assign(organization, {
      description,
      contactPerson,
      contactPhone,
      contactEmail,
      address,
      website,
      certification,
      logo
    });

    if (organization.status === 'rejected') {
      organization.status = 'pending';
      organization.reviewComment = undefined;
      organization.reviewedBy = undefined;
      organization.reviewedAt = undefined;
    }

    await organization.save();

    res.json({
      message: '组织信息更新成功',
      organization
    });
  } catch (error) {
    console.error('更新组织信息错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/pending', auth, authorize('admin'), async (req, res) => {
  try {
    const { page = 1, limit = 10 } = req.query;

    const organizations = await Organization.find({ status: 'pending' })
      .populate('admin', 'username email realName')
      .sort({ createdAt: -1 })
      .limit(limit * 1)
      .skip((page - 1) * limit);

    const total = await Organization.countDocuments({ status: 'pending' });

    res.json({
      organizations,
      total,
      page: parseInt(page),
      pages: Math.ceil(total / limit)
    });
  } catch (error) {
    console.error('获取待审核组织错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/:id', auth, async (req, res) => {
  try {
    const { id } = req.params;
    
    const organization = await Organization.findById(id)
      .populate('admin', 'username email realName');

    if (!organization) {
      return res.status(404).json({ message: '组织不存在' });
    }

    if (organization.status !== 'approved' && 
        req.user.role !== 'admin' && 
        organization.admin.toString() !== req.user._id.toString()) {
      return res.status(403).json({ message: '无权查看此组织信息' });
    }

    const activities = await Activity.find({
      organization: id,
      status: { $in: ['published', 'recruiting', 'ongoing'] }
    }).limit(10).sort({ createdAt: -1 });

    const announcements = await Announcement.find({
      organization: id,
      status: 'published',
      isPublic: true
    }).limit(5).sort({ publishedAt: -1 });

    res.json({
      organization,
      activities,
      announcements
    });
  } catch (error) {
    console.error('获取组织详情错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.put('/:id/review', auth, authorize('admin'), async (req, res) => {
  try {
    const { id } = req.params;
    const { status, reviewComment } = req.body;

    if (!['approved', 'rejected'].includes(status)) {
      return res.status(400).json({ message: '无效的审核状态' });
    }

    const organization = await Organization.findById(id);
    if (!organization) {
      return res.status(404).json({ message: '组织不存在' });
    }

    if (organization.status !== 'pending') {
      return res.status(400).json({ message: '此组织已完成审核' });
    }

    organization.status = status;
    organization.reviewComment = reviewComment;
    organization.reviewedBy = req.user._id;
    organization.reviewedAt = new Date();

    await organization.save();

    res.json({
      message: status === 'approved' ? '组织审核通过' : '组织审核驳回',
      organization
    });
  } catch (error) {
    console.error('审核组织错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/', auth, async (req, res) => {
  try {
    const { page = 1, limit = 10, search, status } = req.query;

    const query = {};
    
    if (req.user.role !== 'admin') {
      query.status = 'approved';
    } else if (status) {
      query.status = status;
    }

    if (search) {
      query.$or = [
        { name: { $regex: search, $options: 'i' } },
        { description: { $regex: search, $options: 'i' } }
      ];
    }

    const organizations = await Organization.find(query)
      .populate('admin', 'username email realName')
      .sort({ createdAt: -1 })
      .limit(limit * 1)
      .skip((page - 1) * limit);

    const total = await Organization.countDocuments(query);

    res.json({
      organizations,
      total,
      page: parseInt(page),
      pages: Math.ceil(total / limit)
    });
  } catch (error) {
    console.error('获取组织列表错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

module.exports = router;
