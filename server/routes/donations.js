const express = require('express');
const { auth, authorize, optionalAuth } = require('../middleware/auth');
const Donation = require('../models/Donation');
const Organization = require('../models/Organization');
const Announcement = require('../models/Announcement');
const User = require('../models/User');

const router = express.Router();

router.post('/', auth, async (req, res) => {
  try {
    const {
      title,
      description,
      type,
      organization,
      materialName,
      quantity,
      items,
      amount,
      method,
      images,
      donorName,
      contactPhone,
      notes
    } = req.body;

    if (!description) {
      return res.status(400).json({ message: '请填写捐赠描述' });
    }

    if (type === 'material') {
      if (!materialName && (!items || items.length === 0)) {
        return res.status(400).json({ message: '物资捐赠请填写物资名称' });
      }
    }

    if (type === 'money' && !amount) {
      return res.status(400).json({ message: '资金捐赠请填写金额' });
    }

    let donationItems = items;
    if (type === 'material' && materialName && !donationItems) {
      donationItems = [{
        name: materialName,
        quantity: quantity || 1,
        unit: '件'
      }];
    }

    const donation = new Donation({
      title: title || description?.substring(0, 50) || '爱心捐赠',
      description,
      type,
      organization: organization || null,
      donor: req.user._id,
      donorName: donorName || req.user.realName || req.user.username,
      contactPhone: contactPhone || req.user.phone,
      items: donationItems,
      materialName,
      quantity,
      amount: type === 'money' ? amount : undefined,
      method: method || 'online',
      images,
      notes,
      status: 'pending'
    });

    await donation.save();

    res.status(201).json({
      message: '捐赠提交成功，请等待组织确认',
      donation
    });
  } catch (error) {
    console.error('创建捐赠错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/', optionalAuth, async (req, res) => {
  try {
    const { 
      page = 1, 
      limit = 10, 
      type, 
      status,
      organization,
      isPublic = 'true'
    } = req.query;

    const query = {};
    
    if (isPublic === 'true') {
      query.isPublic = true;
      query.status = 'received';
    }

    if (type) query.type = type;
    if (status) query.status = status;
    if (organization) query.organization = organization;

    let userDonations = [];
    if (req.user && req.user.role === 'volunteer') {
      userDonations = await Donation.find({ donor: req.user._id });
    }

    const donations = await Donation.find(query)
      .populate('organization', 'name logo')
      .populate('donor', 'username realName avatar')
      .sort({ createdAt: -1 })
      .limit(limit * 1)
      .skip((page - 1) * limit);

    const total = await Donation.countDocuments(query);

    res.json({
      donations,
      userDonations: req.user.role === 'volunteer' ? userDonations : [],
      total,
      page: parseInt(page),
      pages: Math.ceil(total / limit)
    });
  } catch (error) {
    console.error('获取捐赠列表错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/my', auth, async (req, res) => {
  try {
    const { page = 1, limit = 10, status, type } = req.query;

    let query = {};

    if (req.user.role === 'organization') {
      const organization = await Organization.findOne({ admin: req.user._id });
      if (organization) {
        query.organization = organization._id;
      }
    } else {
      query.donor = req.user._id;
    }

    if (status) query.status = status;
    if (type) query.type = type;

    const donations = await Donation.find(query)
      .populate('organization', 'name logo')
      .populate('donor', 'username realName avatar')
      .sort({ createdAt: -1 })
      .limit(limit * 1)
      .skip((page - 1) * limit);

    const total = await Donation.countDocuments(query);

    res.json({
      donations,
      total,
      page: parseInt(page),
      pages: Math.ceil(total / limit)
    });
  } catch (error) {
    console.error('获取我的捐赠错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/:id', auth, async (req, res) => {
  try {
    const { id } = req.params;

    const donation = await Donation.findById(id)
      .populate('organization', 'name logo contactPerson contactPhone')
      .populate('donor', 'username realName email phone')
      .populate('receivedBy', 'username realName');

    if (!donation) {
      return res.status(404).json({ message: '捐赠记录不存在' });
    }

    if (donation.isPublic === false && 
        req.user._id.toString() !== donation.donor._id.toString() &&
        req.user.role !== 'admin') {
      const organization = await Organization.findById(donation.organization);
      if (!organization || organization.admin.toString() !== req.user._id.toString()) {
        return res.status(403).json({ message: '无权查看此捐赠记录' });
      }
    }

    res.json({ donation });
  } catch (error) {
    console.error('获取捐赠详情错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.put('/:id/status', auth, async (req, res) => {
  try {
    const { id } = req.params;
    const { status, isPublic } = req.body;

    const validStatuses = ['approved', 'received', 'rejected', 'cancelled'];
    if (!validStatuses.includes(status)) {
      return res.status(400).json({ message: '无效的状态' });
    }

    const donation = await Donation.findById(id);
    if (!donation) {
      return res.status(404).json({ message: '捐赠记录不存在' });
    }

    const organization = await Organization.findById(donation.organization);
    if (!organization || 
        (organization.admin.toString() !== req.user._id.toString() && 
         req.user.role !== 'admin')) {
      return res.status(403).json({ message: '无权操作此捐赠' });
    }

    donation.status = status;
    if (status === 'received') {
      donation.receivedBy = req.user._id;
      donation.receivedAt = new Date();
    }
    if (isPublic !== undefined) {
      donation.isPublic = isPublic;
    }

    await donation.save();

    res.json({
      message: '状态更新成功',
      donation
    });
  } catch (error) {
    console.error('更新捐赠状态错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.post('/:id/announce', auth, async (req, res) => {
  try {
    const { id } = req.params;
    const { title, content, images, files } = req.body;

    const donation = await Donation.findById(id);
    if (!donation) {
      return res.status(404).json({ message: '捐赠记录不存在' });
    }

    const organization = await Organization.findById(donation.organization);
    if (!organization || 
        (organization.admin.toString() !== req.user._id.toString() && 
         req.user.role !== 'admin')) {
      return res.status(403).json({ message: '无权操作' });
    }

    if (donation.status !== 'received') {
      return res.status(400).json({ message: '只能公示已接收的捐赠' });
    }

    const announcement = new Announcement({
      title: title || `捐赠公示：${donation.title}`,
      content: content || donation.description,
      type: 'donation',
      organization: donation.organization,
      author: req.user._id,
      relatedDonation: donation._id,
      images: images || donation.images,
      files,
      status: 'published',
      isPublic: true,
      publishedAt: new Date()
    });

    await announcement.save();

    res.status(201).json({
      message: '捐赠公示发布成功',
      announcement
    });
  } catch (error) {
    console.error('创建捐赠公示错误:', error);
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
      status: 'received'
    };

    if (type) query.type = type;
    if (organization) query.organization = organization;
    if (startDate || endDate) {
      query.createdAt = {};
      if (startDate) query.createdAt.$gte = new Date(startDate);
      if (endDate) query.createdAt.$lte = new Date(endDate);
    }

    const donations = await Donation.find(query)
      .populate('organization', 'name logo')
      .sort({ receivedAt: -1, createdAt: -1 })
      .limit(limit * 1)
      .skip((page - 1) * limit);

    const total = await Donation.countDocuments(query);

    const stats = await Donation.aggregate([
      { $match: query },
      {
        $group: {
          _id: null,
          totalAmount: { $sum: { $cond: [{ $eq: ['$type', 'money'] }, '$amount', 0] } },
          totalDonations: { $sum: 1 }
        }
      }
    ]);

    res.json({
      donations,
      total,
      page: parseInt(page),
      pages: Math.ceil(total / limit),
      stats: stats[0] || { totalAmount: 0, totalDonations: 0 }
    });
  } catch (error) {
    console.error('获取公开捐赠列表错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

module.exports = router;
