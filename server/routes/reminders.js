const express = require('express');
const router = express.Router();
const { body, validationResult, param, query } = require('express-validator');
const Reminder = require('../models/Reminder');
const auth = require('../middleware/auth');

router.get('/', auth, [
  query('petId').optional().isMongoId().withMessage('无效的宠物ID'),
  query('upcoming').optional().custom((value) => {
    if (value !== 'true' && value !== 'false' && value !== true && value !== false) {
      throw new Error('无效的参数');
    }
    return true;
  }).withMessage('无效的参数')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const { petId, upcoming } = req.query;
    let query = { userId: req.user };

    if (petId) {
      query.petId = petId;
    }

    if (upcoming === 'true') {
      const now = new Date();
      query.reminderDate = { $gte: now };
      query.isCompleted = false;
    }

    const reminders = await Reminder.find(query)
      .populate('petId', 'name species avatar')
      .sort({ reminderDate: 1 });

    res.json({
      success: true,
      data: {
        reminders
      }
    });
  } catch (error) {
    console.error('获取提醒列表错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.get('/:id', auth, [
  param('id').isMongoId().withMessage('无效的提醒ID')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const reminder = await Reminder.findOne({ 
      _id: req.params.id, 
      userId: req.user 
    }).populate('petId', 'name species avatar');
    
    if (!reminder) {
      return res.status(404).json({ 
        success: false, 
        message: '提醒不存在' 
      });
    }

    res.json({
      success: true,
      data: {
        reminder
      }
    });
  } catch (error) {
    console.error('获取提醒信息错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.post('/', auth, [
  body('petId').isMongoId().withMessage('无效的宠物ID'),
  body('type').isIn(['疫苗', '驱虫', '体检', '其他']).withMessage('请选择有效的提醒类型'),
  body('title').notEmpty().withMessage('提醒标题不能为空'),
  body('reminderDate').isISO8601().withMessage('请输入有效的日期')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const { 
      petId, 
      type, 
      title, 
      description, 
      reminderDate, 
      reminderTime,
      isRepeating,
      repeatInterval,
      repeatFrequency
    } = req.body;

    const reminder = new Reminder({
      userId: req.user,
      petId,
      type,
      title,
      description,
      reminderDate,
      reminderTime: reminderTime || '09:00',
      isRepeating: isRepeating || false,
      repeatInterval: repeatInterval || '月',
      repeatFrequency: repeatFrequency || 1
    });

    await reminder.save();

    res.status(201).json({
      success: true,
      message: '提醒创建成功',
      data: {
        reminder
      }
    });
  } catch (error) {
    console.error('创建提醒错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.put('/:id', auth, [
  param('id').isMongoId().withMessage('无效的提醒ID')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const { 
      type, 
      title, 
      description, 
      reminderDate, 
      reminderTime,
      isRepeating,
      repeatInterval,
      repeatFrequency,
      isCompleted
    } = req.body;

    const reminder = await Reminder.findOne({ 
      _id: req.params.id, 
      userId: req.user 
    });
    
    if (!reminder) {
      return res.status(404).json({ 
        success: false, 
        message: '提醒不存在' 
      });
    }

    if (type !== undefined) reminder.type = type;
    if (title !== undefined) reminder.title = title;
    if (description !== undefined) reminder.description = description;
    if (reminderDate !== undefined) reminder.reminderDate = reminderDate;
    if (reminderTime !== undefined) reminder.reminderTime = reminderTime;
    if (isRepeating !== undefined) reminder.isRepeating = isRepeating;
    if (repeatInterval !== undefined) reminder.repeatInterval = repeatInterval;
    if (repeatFrequency !== undefined) reminder.repeatFrequency = repeatFrequency;
    if (isCompleted !== undefined) {
      reminder.isCompleted = isCompleted;
      if (isCompleted) {
        reminder.completedDate = Date.now();
      }
    }

    await reminder.save();

    res.json({
      success: true,
      message: '提醒更新成功',
      data: {
        reminder
      }
    });
  } catch (error) {
    console.error('更新提醒错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.delete('/:id', auth, [
  param('id').isMongoId().withMessage('无效的提醒ID')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const reminder = await Reminder.findOneAndDelete({ 
      _id: req.params.id, 
      userId: req.user 
    });
    
    if (!reminder) {
      return res.status(404).json({ 
        success: false, 
        message: '提醒不存在' 
      });
    }

    res.json({
      success: true,
      message: '提醒删除成功'
    });
  } catch (error) {
    console.error('删除提醒错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

module.exports = router;