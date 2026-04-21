const express = require('express');
const { body, validationResult } = require('express-validator');
const Class = require('../models/Class');
const { authenticate, authorize } = require('../middleware/auth');
const { logOperation } = require('../middleware/logger');

const router = express.Router();

router.get('/', authenticate, async (req, res) => {
  try {
    let classes;
    if (req.user.role === 'teacher') {
      classes = await Class.find({ teacher: req.user._id })
        .populate('teacher', 'name')
        .populate('students', 'name studentId');
    } else {
      classes = await Class.find()
        .populate('teacher', 'name')
        .populate('students', 'name studentId');
    }
    
    res.json({ classes });
  } catch (error) {
    res.status(500).json({ message: '获取班级列表失败', error: error.message });
  }
});

router.get('/:id', authenticate, async (req, res) => {
  try {
    const classData = await Class.findById(req.params.id)
      .populate('teacher', 'name')
      .populate('students', 'name studentId gender phone email');
    
    if (!classData) {
      return res.status(404).json({ message: '班级不存在' });
    }
    
    res.json({ class: classData });
  } catch (error) {
    res.status(500).json({ message: '获取班级信息失败', error: error.message });
  }
});

router.post('/', authenticate, authorize('teacher'), [
  body('name').notEmpty().withMessage('班级名称不能为空'),
  logOperation('class', '创建班级')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { name, description } = req.body;

    const newClass = new Class({
      name,
      description,
      teacher: req.user._id
    });

    await newClass.save();
    await newClass.populate('teacher', 'name');

    res.status(201).json({
      message: '班级创建成功',
      class: newClass
    });
  } catch (error) {
    res.status(500).json({ message: '创建班级失败', error: error.message });
  }
});

router.put('/:id', authenticate, authorize('teacher'), [
  body('name').optional().notEmpty().withMessage('班级名称不能为空'),
  logOperation('class', '更新班级信息')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { name, description } = req.body;
    
    const classData = await Class.findOne({
      _id: req.params.id,
      teacher: req.user._id
    });
    
    if (!classData) {
      return res.status(404).json({ message: '班级不存在或您没有权限修改此班级' });
    }

    if (name) classData.name = name;
    if (description !== undefined) classData.description = description;

    await classData.save();
    await classData.populate('teacher', 'name');

    res.json({
      message: '班级信息更新成功',
      class: classData
    });
  } catch (error) {
    res.status(500).json({ message: '更新班级信息失败', error: error.message });
  }
});

router.delete('/:id', authenticate, authorize('teacher'), [
  logOperation('class', '删除班级')
], async (req, res) => {
  try {
    const classData = await Class.findOne({
      _id: req.params.id,
      teacher: req.user._id
    });
    
    if (!classData) {
      return res.status(404).json({ message: '班级不存在或您没有权限删除此班级' });
    }

    if (classData.students.length > 0) {
      return res.status(400).json({ message: '班级中还有学生，无法删除' });
    }

    await Class.findByIdAndDelete(req.params.id);

    res.json({ message: '班级删除成功' });
  } catch (error) {
    res.status(500).json({ message: '删除班级失败', error: error.message });
  }
});

module.exports = router;
