const express = require('express');
const router = express.Router();
const { body, validationResult, param, query } = require('express-validator');
const DailyRecord = require('../models/DailyRecord');
const auth = require('../middleware/auth');

router.get('/', auth, [
  query('petId').optional().isMongoId().withMessage('无效的宠物ID'),
  query('date').optional().isISO8601().withMessage('无效的日期格式')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const { petId, date } = req.query;
    let query = { userId: req.user };

    if (petId) {
      query.petId = petId;
    }

    if (date) {
      const startDate = new Date(date);
      startDate.setHours(0, 0, 0, 0);
      const endDate = new Date(date);
      endDate.setHours(23, 59, 59, 999);
      query.recordDate = { $gte: startDate, $lte: endDate };
    }

    const records = await DailyRecord.find(query)
      .populate('petId', 'name species avatar')
      .sort({ recordDate: -1 });

    res.json({
      success: true,
      data: {
        records
      }
    });
  } catch (error) {
    console.error('获取日常记录错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.post('/', auth, [
  body('petId').isMongoId().withMessage('无效的宠物ID')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const { petId, recordDate, meals, bowelMovements, exercises, notes } = req.body;

    const record = new DailyRecord({
      userId: req.user,
      petId,
      recordDate: recordDate || Date.now(),
      meals: meals || [],
      bowelMovements: bowelMovements || [],
      exercises: exercises || [],
      notes
    });

    await record.save();

    res.status(201).json({
      success: true,
      message: '日常记录添加成功',
      data: {
        record
      }
    });
  } catch (error) {
    console.error('添加日常记录错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.put('/:id', auth, [
  param('id').isMongoId().withMessage('无效的记录ID')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const { recordDate, meals, bowelMovements, exercises, notes } = req.body;

    const record = await DailyRecord.findOne({ 
      _id: req.params.id, 
      userId: req.user 
    });
    
    if (!record) {
      return res.status(404).json({ 
        success: false, 
        message: '记录不存在' 
      });
    }

    if (recordDate !== undefined) record.recordDate = recordDate;
    if (meals !== undefined) record.meals = meals;
    if (bowelMovements !== undefined) record.bowelMovements = bowelMovements;
    if (exercises !== undefined) record.exercises = exercises;
    if (notes !== undefined) record.notes = notes;

    await record.save();

    res.json({
      success: true,
      message: '日常记录更新成功',
      data: {
        record
      }
    });
  } catch (error) {
    console.error('更新日常记录错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.delete('/:id', auth, [
  param('id').isMongoId().withMessage('无效的记录ID')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const record = await DailyRecord.findOneAndDelete({ 
      _id: req.params.id, 
      userId: req.user 
    });
    
    if (!record) {
      return res.status(404).json({ 
        success: false, 
        message: '记录不存在' 
      });
    }

    res.json({
      success: true,
      message: '日常记录删除成功'
    });
  } catch (error) {
    console.error('删除日常记录错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

module.exports = router;