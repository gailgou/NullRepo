const express = require('express');
const { body, validationResult } = require('express-validator');
const { auth, authorize, optionalAuth } = require('../middleware/auth');
const Activity = require('../models/Activity');
const Organization = require('../models/Organization');
const ActivityRegistration = require('../models/ActivityRegistration');
const ServiceHours = require('../models/ServiceHours');
const User = require('../models/User');
const Announcement = require('../models/Announcement');

const router = express.Router();

router.post('/', auth, async (req, res) => {
  try {
    if (req.user.role !== 'organization') {
      return res.status(403).json({ message: '只有公益组织才能发布活动' });
    }

    const organization = await Organization.findOne({ admin: req.user._id });
    if (!organization) {
      return res.status(404).json({ message: '您还未注册公益组织' });
    }

    if (organization.status !== 'approved') {
      return res.status(400).json({ message: '您的组织还未通过审核，无法发布活动' });
    }

    const {
      title,
      description,
      location,
      startDate,
      endDate,
      deadline,
      maxParticipants,
      requiredSkills,
      category,
      images,
      contactPerson,
      contactPhone
    } = req.body;

    const activity = new Activity({
      title,
      description,
      organization: organization._id,
      organizer: req.user._id,
      location,
      startDate,
      endDate,
      deadline,
      maxParticipants: maxParticipants || 100,
      requiredSkills,
      category,
      images,
      contactPerson,
      contactPhone
    });

    await activity.save();

    res.status(201).json({
      message: '活动创建成功',
      activity
    });
  } catch (error) {
    console.error('创建活动错误:', error);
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
      organization,
      search,
      isPublic = 'true'
    } = req.query;

    const query = {};
    
    if (isPublic === 'true') {
      query.isPublic = true;
      query.status = { $in: ['published', 'recruiting', 'ongoing'] };
    }

    if (category) query.category = category;
    if (status) query.status = status;
    if (organization) query.organization = organization;
    
    if (search) {
      query.$or = [
        { title: { $regex: search, $options: 'i' } },
        { description: { $regex: search, $options: 'i' } }
      ];
    }

    const activities = await Activity.find(query)
      .populate('organization', 'name logo')
      .populate('organizer', 'username realName')
      .sort({ createdAt: -1 })
      .limit(limit * 1)
      .skip((page - 1) * limit);

    const total = await Activity.countDocuments(query);

    let userRegistrations = [];
    if (req.user) {
      userRegistrations = await ActivityRegistration.find({
        volunteer: req.user._id,
        activity: { $in: activities.map(a => a._id) }
      }).select('activity status');
    }

    res.json({
      activities,
      userRegistrations,
      total,
      page: parseInt(page),
      pages: Math.ceil(total / limit)
    });
  } catch (error) {
    console.error('获取活动列表错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/my', auth, async (req, res) => {
  try {
    const { page = 1, limit = 10, status } = req.query;

    let query = {};

    if (req.user.role === 'organization') {
      const organization = await Organization.findOne({ admin: req.user._id });
      if (organization) {
        query.organization = organization._id;
      }
    } else if (req.user.role === 'volunteer') {
      const registrations = await ActivityRegistration.find({ 
        volunteer: req.user._id 
      }).select('activity');
      query._id = { $in: registrations.map(r => r.activity) };
    }

    if (status) query.status = status;

    const activities = await Activity.find(query)
      .populate('organization', 'name logo')
      .populate('organizer', 'username realName')
      .sort({ createdAt: -1 })
      .limit(limit * 1)
      .skip((page - 1) * limit);

    const total = await Activity.countDocuments(query);

    let registrations = [];
    if (req.user.role === 'volunteer') {
      registrations = await ActivityRegistration.find({
        volunteer: req.user._id,
        activity: { $in: activities.map(a => a._id) }
      }).populate('activity', '_id');
    }

    res.json({
      activities,
      registrations,
      total,
      page: parseInt(page),
      pages: Math.ceil(total / limit)
    });
  } catch (error) {
    console.error('获取我的活动错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/:id', optionalAuth, async (req, res) => {
  try {
    const { id } = req.params;

    const activity = await Activity.findById(id)
      .populate('organization', 'name logo contactPerson contactPhone')
      .populate('organizer', 'username realName email');

    if (!activity) {
      return res.status(404).json({ message: '活动不存在' });
    }

    let userRegistration = null;
    if (req.user) {
      userRegistration = await ActivityRegistration.findOne({
        activity: id,
        volunteer: req.user._id
      });
    }

    const registrations = await ActivityRegistration.find({
      activity: id,
      status: { $in: ['approved', 'attended', 'completed'] }
    }).populate('volunteer', 'username realName avatar')
      .sort({ appliedAt: -1 });

    res.json({
      activity,
      userRegistration,
      registrations
    });
  } catch (error) {
    console.error('获取活动详情错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.put('/:id', auth, async (req, res) => {
  try {
    const { id } = req.params;

    const activity = await Activity.findById(id);
    if (!activity) {
      return res.status(404).json({ message: '活动不存在' });
    }

    const organization = await Organization.findById(activity.organization);
    if (!organization || 
        (organization.admin.toString() !== req.user._id.toString() && 
         req.user.role !== 'admin')) {
      return res.status(403).json({ message: '无权修改此活动' });
    }

    const {
      title,
      description,
      location,
      startDate,
      endDate,
      deadline,
      maxParticipants,
      requiredSkills,
      category,
      images,
      status,
      contactPerson,
      contactPhone
    } = req.body;

    Object.assign(activity, {
      title,
      description,
      location,
      startDate,
      endDate,
      deadline,
      maxParticipants,
      requiredSkills,
      category,
      images,
      status,
      contactPerson,
      contactPhone
    });

    await activity.save();

    res.json({
      message: '活动更新成功',
      activity
    });
  } catch (error) {
    console.error('更新活动错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.post('/:id/register', auth, async (req, res) => {
  try {
    const { id } = req.params;

    if (req.user.role !== 'volunteer') {
      return res.status(403).json({ message: '只有志愿者才能报名活动' });
    }

    const activity = await Activity.findById(id);
    if (!activity) {
      return res.status(404).json({ message: '活动不存在' });
    }

    if (activity.status !== 'recruiting' && activity.status !== 'published') {
      return res.status(400).json({ message: '此活动当前不可报名' });
    }

    const now = new Date();
    if (now > new Date(activity.deadline)) {
      return res.status(400).json({ message: '报名已截止' });
    }

    const existingRegistration = await ActivityRegistration.findOne({
      activity: id,
      volunteer: req.user._id
    });

    if (existingRegistration) {
      return res.status(400).json({ message: '您已报名此活动' });
    }

    if (activity.currentParticipants >= activity.maxParticipants) {
      return res.status(400).json({ message: '活动人数已满' });
    }

    const registration = new ActivityRegistration({
      activity: id,
      volunteer: req.user._id,
      organization: activity.organization,
      skills: req.user.skills
    });

    await registration.save();

    activity.currentParticipants += 1;
    await activity.save();

    res.status(201).json({
      message: '报名成功，请等待审核',
      registration
    });
  } catch (error) {
    console.error('报名活动错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/:id/registrations', auth, async (req, res) => {
  try {
    const { id } = req.params;
    const { page = 1, limit = 20, status } = req.query;

    const activity = await Activity.findById(id);
    if (!activity) {
      return res.status(404).json({ message: '活动不存在' });
    }

    const organization = await Organization.findById(activity.organization);
    if (!organization || 
        (organization.admin.toString() !== req.user._id.toString() && 
         req.user.role !== 'admin')) {
      return res.status(403).json({ message: '无权查看报名列表' });
    }

    const query = { activity: id };
    if (status) query.status = status;

    const registrations = await ActivityRegistration.find(query)
      .populate('volunteer', 'username realName email phone avatar skills')
      .sort({ appliedAt: -1 })
      .limit(limit * 1)
      .skip((page - 1) * limit);

    const total = await ActivityRegistration.countDocuments(query);

    res.json({
      registrations,
      total,
      page: parseInt(page),
      pages: Math.ceil(total / limit)
    });
  } catch (error) {
    console.error('获取报名列表错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.put('/registrations/:regId/status', auth, async (req, res) => {
  try {
    const { regId } = req.params;
    const { status } = req.body;

    const validStatuses = ['approved', 'rejected', 'attended', 'completed'];
    if (!validStatuses.includes(status)) {
      return res.status(400).json({ message: '无效的状态' });
    }

    const registration = await ActivityRegistration.findById(regId)
      .populate('activity');

    if (!registration) {
      return res.status(404).json({ message: '报名记录不存在' });
    }

    const organization = await Organization.findById(registration.organization);
    if (!organization || 
        (organization.admin.toString() !== req.user._id.toString() && 
         req.user.role !== 'admin')) {
      return res.status(403).json({ message: '无权操作此报名' });
    }

    registration.status = status;
    if (status === 'approved' || status === 'rejected') {
      registration.approvedBy = req.user._id;
      registration.approvedAt = new Date();
    }

    await registration.save();

    res.json({
      message: '状态更新成功',
      registration
    });
  } catch (error) {
    console.error('更新报名状态错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.post('/registrations/:regId/hours', auth, async (req, res) => {
  try {
    const { regId } = req.params;
    const { hours, description } = req.body;

    const registration = await ActivityRegistration.findById(regId)
      .populate('activity');

    if (!registration) {
      return res.status(404).json({ message: '报名记录不存在' });
    }

    const organization = await Organization.findById(registration.organization);
    if (!organization || 
        (organization.admin.toString() !== req.user._id.toString() && 
         req.user.role !== 'admin')) {
      return res.status(403).json({ message: '无权操作' });
    }

    if (registration.status !== 'attended' && registration.status !== 'completed') {
      return res.status(400).json({ message: '只能为已参与的活动记录时长' });
    }

    registration.serviceHours = hours;
    registration.hoursApproved = true;
    registration.hoursApprovedBy = req.user._id;
    registration.hoursApprovedAt = new Date();
    await registration.save();

    const serviceHours = new ServiceHours({
      volunteer: registration.volunteer,
      activity: registration.activity,
      organization: registration.organization,
      hours,
      date: new Date(),
      description,
      type: 'activity',
      registration: registration._id,
      approvedBy: req.user._id,
      approvedAt: new Date()
    });

    await serviceHours.save();

    res.json({
      message: '服务时长记录成功',
      serviceHours
    });
  } catch (error) {
    console.error('记录服务时长错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

module.exports = router;
