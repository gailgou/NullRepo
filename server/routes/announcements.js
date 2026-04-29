const express = require('express');
const { auth, authorize } = require('../middleware/auth');
const Announcement = require('../models/Announcement');
const Organization = require('../models/Organization');
const Donation = require('../models/Donation');
const Activity = require('../models/Activity');

const router = express.Router();

router.post('/', auth, async (req, res) => {
  try {
    const {
      title,
      content,
      type,
      images,
      files,
      relatedDonation,
      relatedActivity,
      isPublic
    } = req.body;

    let organization = null;

    if (req.user.role === 'admin') {
    } else if (req.user.role === 'organization') {
      organization = await Organization.findOne({ admin: req.user._id });
      if (!organization) {
        return res.status(400).json({ message: '您还未注册公益组织' });
      }
      if (organization.status !== 'approved') {
        return res.status(400).json({ message: '您的组织还未通过审核' });
      }
    } else {
      return res.status(403).json({ message: '只有组织和管理员才能发布公示' });
    }

    const announcement = new Announcement({
      title,
      content,
      type,
      organization: organization ? organization._id : undefined,
      author: req.user._id,
      relatedDonation,
      relatedActivity,
      images,
      files,
      isPublic: isPublic !== undefined ? isPublic : true,
      status: 'published',
      publishedAt: new Date()
    });

    await announcement.save();

    res.status(201).json({
      message: '公示发布成功',
      announcement
    });
  } catch (error) {
    console.error('创建公示错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/', auth, async (req, res) => {
  try {
    const { 
      page = 1, 
      limit = 10, 
      type, 
      organization,
      search,
      isPublic = 'true'
    } = req.query;

    const query = {};
    
    if (isPublic === 'true') {
      query.isPublic = true;
      query.status = 'published';
    }

    if (type) query.type = type;
    if (organization) query.organization = organization;
    
    if (search) {
      query.$or = [
        { title: { $regex: search, $options: 'i' } },
        { content: { $regex: search, $options: 'i' } }
      ];
    }

    const announcements = await Announcement.find(query)
      .populate('organization', 'name logo')
      .populate('author', 'username realName avatar')
      .populate('relatedDonation', 'title type amount items')
      .populate('relatedActivity', 'title startDate endDate location')
      .sort({ publishedAt: -1, createdAt: -1 })
      .limit(limit * 1)
      .skip((page - 1) * limit);

    const total = await Announcement.countDocuments(query);

    res.json({
      announcements,
      total,
      page: parseInt(page),
      pages: Math.ceil(total / limit)
    });
  } catch (error) {
    console.error('获取公示列表错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/my', auth, async (req, res) => {
  try {
    const { page = 1, limit = 10, type } = req.query;

    let query = {};

    if (req.user.role === 'organization') {
      const organization = await Organization.findOne({ admin: req.user._id });
      if (organization) {
        query.organization = organization._id;
      }
    } else if (req.user.role === 'volunteer') {
      return res.status(403).json({ message: '志愿者无法发布公示' });
    }

    if (type) query.type = type;

    const announcements = await Announcement.find(query)
      .populate('organization', 'name logo')
      .populate('author', 'username realName')
      .populate('relatedDonation', 'title type amount')
      .populate('relatedActivity', 'title startDate')
      .sort({ createdAt: -1 })
      .limit(limit * 1)
      .skip((page - 1) * limit);

    const total = await Announcement.countDocuments(query);

    res.json({
      announcements,
      total,
      page: parseInt(page),
      pages: Math.ceil(total / limit)
    });
  } catch (error) {
    console.error('获取我的公示错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/:id', auth, async (req, res) => {
  try {
    const { id } = req.params;

    const announcement = await Announcement.findById(id)
      .populate('organization', 'name logo contactPerson contactPhone')
      .populate('author', 'username realName email')
      .populate('relatedDonation', 'title type amount items donor donorName')
      .populate('relatedActivity', 'title description startDate endDate location');

    if (!announcement) {
      return res.status(404).json({ message: '公示不存在' });
    }

    if (!announcement.isPublic && req.user.role !== 'admin') {
      const organization = await Organization.findById(announcement.organization);
      if (!organization || organization.admin.toString() !== req.user._id.toString()) {
        return res.status(403).json({ message: '无权查看此公示' });
      }
    }

    if (announcement.viewCount !== undefined) {
      announcement.viewCount += 1;
    } else {
      announcement.viewCount = 1;
    }
    await announcement.save();

    res.json({ announcement });
  } catch (error) {
    console.error('获取公示详情错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.put('/:id', auth, async (req, res) => {
  try {
    const { id } = req.params;

    const announcement = await Announcement.findById(id);
    if (!announcement) {
      return res.status(404).json({ message: '公示不存在' });
    }

    const isAuthorized = 
      req.user.role === 'admin' ||
      announcement.author.toString() === req.user._id.toString();

    if (!isAuthorized) {
      return res.status(403).json({ message: '无权修改此公示' });
    }

    const {
      title,
      content,
      type,
      images,
      files,
      relatedDonation,
      relatedActivity,
      isPublic,
      status
    } = req.body;

    Object.assign(announcement, {
      title,
      content,
      type,
      images,
      files,
      relatedDonation,
      relatedActivity,
      isPublic,
      status,
      updatedAt: new Date()
    });

    if (status === 'published' && !announcement.publishedAt) {
      announcement.publishedAt = new Date();
    }

    await announcement.save();

    res.json({
      message: '公示更新成功',
      announcement
    });
  } catch (error) {
    console.error('更新公示错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.delete('/:id', auth, async (req, res) => {
  try {
    const { id } = req.params;

    const announcement = await Announcement.findById(id);
    if (!announcement) {
      return res.status(404).json({ message: '公示不存在' });
    }

    const isAuthorized = 
      req.user.role === 'admin' ||
      announcement.author.toString() === req.user._id.toString();

    if (!isAuthorized) {
      return res.status(403).json({ message: '无权删除此公示' });
    }

    await Announcement.findByIdAndDelete(id);

    res.json({ message: '公示删除成功' });
  } catch (error) {
    console.error('删除公示错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/public/list', async (req, res) => {
  try {
    const { 
      page = 1, 
      limit = 10, 
      type,
      organization,
      startDate,
      endDate
    } = req.query;

    const query = {
      isPublic: true,
      status: 'published'
    };

    if (type) query.type = type;
    if (organization) query.organization = organization;
    if (startDate || endDate) {
      query.publishedAt = {};
      if (startDate) query.publishedAt.$gte = new Date(startDate);
      if (endDate) query.publishedAt.$lte = new Date(endDate);
    }

    const announcements = await Announcement.find(query)
      .populate('organization', 'name logo')
      .populate('author', 'username realName')
      .sort({ publishedAt: -1, createdAt: -1 })
      .limit(limit * 1)
      .skip((page - 1) * limit);

    const total = await Announcement.countDocuments(query);

    const stats = await Announcement.aggregate([
      { $match: query },
      {
        $group: {
          _id: '$type',
          count: { $sum: 1 }
        }
      }
    ]);

    res.json({
      announcements,
      total,
      page: parseInt(page),
      pages: Math.ceil(total / limit),
      stats
    });
  } catch (error) {
    console.error('获取公开公示列表错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

module.exports = router;
