const express = require('express');
const { auth, authorize, optionalAuth } = require('../middleware/auth');
const Need = require('../models/Need');
const Organization = require('../models/Organization');
const Activity = require('../models/Activity');
const Announcement = require('../models/Announcement');

const router = express.Router();

router.post('/', auth, async (req, res) => {
  try {
    const {
      title,
      description,
      category,
      contactPerson,
      contactPhone,
      location,
      urgency,
      deadline,
      images
    } = req.body;

    const need = new Need({
      title,
      description,
      category,
      publisher: req.user._id,
      contactPerson: contactPerson || req.user.realName || req.user.username,
      contactPhone: contactPhone || req.user.phone,
      location,
      urgency,
      deadline,
      images,
      status: 'published',
      isPublic: true
    });

    await need.save();

    res.status(201).json({
      message: '帮扶需求发布成功',
      need
    });
  } catch (error) {
    console.error('发布帮扶需求错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/', optionalAuth, async (req, res) => {
  try {
    const { 
      page = 1, 
      limit = 10, 
      category, 
      status,
      urgency,
      search,
      isPublic = 'true'
    } = req.query;

    const query = {};
    
    if (isPublic === 'true') {
      query.isPublic = true;
      query.status = { $in: ['published', 'matched', 'processing'] };
    }

    if (category) query.category = category;
    if (status) query.status = status;
    if (urgency) query.urgency = urgency;
    
    if (search) {
      query.$or = [
        { title: { $regex: search, $options: 'i' } },
        { description: { $regex: search, $options: 'i' } }
      ];
    }

    const needs = await Need.find(query)
      .populate('publisher', 'username realName avatar')
      .populate('matchedOrganization', 'name logo')
      .populate('matchedActivity', 'title startDate location')
      .populate('matchedBy', 'username realName')
      .sort({ 
        urgency: -1, 
        createdAt: -1 
      })
      .limit(limit * 1)
      .skip((page - 1) * limit);

    const total = await Need.countDocuments(query);

    let myNeeds = [];
    if (req.user) {
      myNeeds = await Need.find({ publisher: req.user._id });
    }

    res.json({
      needs,
      myNeeds,
      total,
      page: parseInt(page),
      pages: Math.ceil(total / limit)
    });
  } catch (error) {
    console.error('获取帮扶需求列表错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/my', auth, async (req, res) => {
  try {
    const { page = 1, limit = 10, status } = req.query;

    let query = {};

    if (req.user.role === 'admin') {
    } else if (req.user.role === 'organization') {
      const organization = await Organization.findOne({ admin: req.user._id });
      if (organization) {
        query.matchedOrganization = organization._id;
      } else {
        return res.json({ needs: [], total: 0, page: 1, pages: 0 });
      }
    } else {
      query.publisher = req.user._id;
    }

    if (status) query.status = status;

    const needs = await Need.find(query)
      .populate('publisher', 'username realName avatar')
      .populate('matchedOrganization', 'name logo')
      .populate('matchedActivity', 'title startDate location')
      .populate('matchedBy', 'username realName')
      .sort({ createdAt: -1 })
      .limit(limit * 1)
      .skip((page - 1) * limit);

    const total = await Need.countDocuments(query);

    res.json({
      needs,
      total,
      page: parseInt(page),
      pages: Math.ceil(total / limit)
    });
  } catch (error) {
    console.error('获取我的帮扶需求错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/:id', optionalAuth, async (req, res) => {
  try {
    const { id } = req.params;

    const need = await Need.findById(id)
      .populate('publisher', 'username realName email phone avatar')
      .populate('matchedOrganization', 'name logo contactPerson contactPhone')
      .populate('matchedActivity', 'title description startDate endDate location')
      .populate('matchedBy', 'username realName');

    if (!need) {
      return res.status(404).json({ message: '帮扶需求不存在' });
    }

    if (need.isPublic === false && 
        req.user && 
        req.user._id.toString() !== need.publisher._id.toString() &&
        req.user.role !== 'admin') {
      const organization = await Organization.findById(need.matchedOrganization);
      if (!organization || organization.admin.toString() !== req.user._id.toString()) {
        return res.status(403).json({ message: '无权查看此需求' });
      }
    }

    res.json({ need });
  } catch (error) {
    console.error('获取帮扶需求详情错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.put('/:id', auth, async (req, res) => {
  try {
    const { id } = req.params;

    const need = await Need.findById(id);
    if (!need) {
      return res.status(404).json({ message: '帮扶需求不存在' });
    }

    if (need.publisher.toString() !== req.user._id.toString() && req.user.role !== 'admin') {
      return res.status(403).json({ message: '无权修改此需求' });
    }

    if (need.status !== 'published') {
      return res.status(400).json({ message: '只能编辑待对接的需求' });
    }

    const {
      title,
      description,
      category,
      contactPerson,
      contactPhone,
      location,
      urgency,
      deadline,
      images
    } = req.body;

    Object.assign(need, {
      title,
      description,
      category,
      contactPerson,
      contactPhone,
      location,
      urgency,
      deadline,
      images
    });

    await need.save();

    res.json({
      message: '帮扶需求更新成功',
      need
    });
  } catch (error) {
    console.error('更新帮扶需求错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.put('/:id/cancel', auth, async (req, res) => {
  try {
    const { id } = req.params;

    const need = await Need.findById(id);
    if (!need) {
      return res.status(404).json({ message: '帮扶需求不存在' });
    }

    if (need.publisher.toString() !== req.user._id.toString() && req.user.role !== 'admin') {
      return res.status(403).json({ message: '无权操作此需求' });
    }

    if (need.status !== 'published') {
      return res.status(400).json({ message: '只能取消待对接的需求' });
    }

    need.status = 'cancelled';
    await need.save();

    res.json({
      message: '帮扶需求已取消',
      need
    });
  } catch (error) {
    console.error('取消帮扶需求错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.put('/:id/match', auth, async (req, res) => {
  try {
    const { id } = req.params;
    const { organizationId, activityId, solution, adminNotes } = req.body;

    let targetOrgId = organizationId;
    
    if (req.user.role === 'organization') {
      const userOrg = await Organization.findOne({ admin: req.user._id });
      if (!userOrg) {
        return res.status(400).json({ message: '您还未注册公益组织' });
      }
      if (userOrg.status !== 'approved') {
        return res.status(400).json({ message: '您的组织还未通过审核' });
      }
      targetOrgId = userOrg._id;
    } else if (req.user.role !== 'admin') {
      return res.status(403).json({ message: '只有管理员和公益组织可以对接需求' });
    } else if (!targetOrgId) {
      return res.status(400).json({ message: '请选择对接的公益组织' });
    }

    const need = await Need.findById(id);
    if (!need) {
      return res.status(404).json({ message: '帮扶需求不存在' });
    }

    if (need.status !== 'published') {
      return res.status(400).json({ message: '此需求已完成对接或已取消' });
    }

    const org = await Organization.findById(targetOrgId);
    if (!org || org.status !== 'approved') {
      return res.status(400).json({ message: '无效的公益组织' });
    }

    need.status = 'matched';
    need.matchedOrganization = targetOrgId;
    need.matchedBy = req.user._id;
    need.matchedAt = new Date();
    need.solution = solution;
    need.adminNotes = adminNotes;

    if (activityId) {
      const activity = await Activity.findById(activityId);
      if (activity && activity.organization.toString() === targetOrgId) {
        need.matchedActivity = activityId;
        need.status = 'processing';
      }
    }

    await need.save();

    res.json({
      message: '帮扶需求对接成功',
      need
    });
  } catch (error) {
    console.error('对接帮扶需求错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.put('/:id/complete', auth, async (req, res) => {
  try {
    const { id } = req.params;
    const { solution } = req.body;

    const need = await Need.findById(id);
    if (!need) {
      return res.status(404).json({ message: '帮扶需求不存在' });
    }

    const isAuthorized = 
      req.user.role === 'admin' ||
      (need.matchedOrganization && (
        await Organization.findById(need.matchedOrganization)
      )?.admin.toString() === req.user._id.toString());

    if (!isAuthorized) {
      return res.status(403).json({ message: '无权操作此需求' });
    }

    if (need.status !== 'matched' && need.status !== 'processing') {
      return res.status(400).json({ message: '只有对接中的需求才能完成' });
    }

    need.status = 'completed';
    need.completedAt = new Date();
    if (solution) need.solution = solution;

    await need.save();

    res.json({
      message: '帮扶需求已完成',
      need
    });
  } catch (error) {
    console.error('完成帮扶需求错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/public/list', async (req, res) => {
  try {
    const { 
      page = 1, 
      limit = 10, 
      category,
      urgency,
      startDate,
      endDate
    } = req.query;

    const query = {
      isPublic: true,
      status: { $in: ['published', 'matched', 'processing', 'completed'] }
    };

    if (category) query.category = category;
    if (urgency) query.urgency = urgency;
    if (startDate || endDate) {
      query.createdAt = {};
      if (startDate) query.createdAt.$gte = new Date(startDate);
      if (endDate) query.createdAt.$lte = new Date(endDate);
    }

    const needs = await Need.find(query)
      .populate('publisher', 'username realName avatar')
      .populate('matchedOrganization', 'name logo')
      .sort({ 
        urgency: -1, 
        createdAt: -1 
      })
      .limit(limit * 1)
      .skip((page - 1) * limit);

    const total = await Need.countDocuments(query);

    const stats = await Need.aggregate([
      { $match: { isPublic: true } },
      {
        $group: {
          _id: '$status',
          count: { $sum: 1 }
        }
      }
    ]);

    res.json({
      needs,
      total,
      page: parseInt(page),
      pages: Math.ceil(total / limit),
      stats
    });
  } catch (error) {
    console.error('获取公开帮扶需求列表错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

module.exports = router;
