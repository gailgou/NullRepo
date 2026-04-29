const express = require('express');
const router = express.Router();
const { body, validationResult, param } = require('express-validator');
const Pet = require('../models/Pet');
const auth = require('../middleware/auth');

router.get('/', auth, async (req, res) => {
  try {
    const pets = await Pet.find({ userId: req.user }).sort({ createdAt: -1 });
    
    res.json({
      success: true,
      data: {
        pets
      }
    });
  } catch (error) {
    console.error('获取宠物列表错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.get('/:id', auth, [
  param('id').isMongoId().withMessage('无效的宠物ID')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const pet = await Pet.findOne({ 
      _id: req.params.id, 
      userId: req.user 
    });
    
    if (!pet) {
      return res.status(404).json({ 
        success: false, 
        message: '宠物不存在' 
      });
    }

    res.json({
      success: true,
      data: {
        pet
      }
    });
  } catch (error) {
    console.error('获取宠物信息错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.post('/', auth, [
  body('name').notEmpty().withMessage('宠物名称不能为空'),
  body('species').isIn(['狗', '猫', '鸟', '兔子', '仓鼠', '其他']).withMessage('请选择有效的宠物种类')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const { name, species, breed, gender, birthDate, weight, avatar, description, isNeutered } = req.body;

    const pet = new Pet({
      userId: req.user,
      name,
      species,
      breed,
      gender,
      birthDate,
      weight,
      avatar,
      description,
      isNeutered
    });

    await pet.save();

    res.status(201).json({
      success: true,
      message: '宠物添加成功',
      data: {
        pet
      }
    });
  } catch (error) {
    console.error('添加宠物错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.put('/:id', auth, [
  param('id').isMongoId().withMessage('无效的宠物ID'),
  body('name').optional().notEmpty().withMessage('宠物名称不能为空'),
  body('species').optional().isIn(['狗', '猫', '鸟', '兔子', '仓鼠', '其他']).withMessage('请选择有效的宠物种类')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const { name, species, breed, gender, birthDate, weight, avatar, description, isNeutered } = req.body;

    const pet = await Pet.findOne({ 
      _id: req.params.id, 
      userId: req.user 
    });
    
    if (!pet) {
      return res.status(404).json({ 
        success: false, 
        message: '宠物不存在' 
      });
    }

    if (name !== undefined) pet.name = name;
    if (species !== undefined) pet.species = species;
    if (breed !== undefined) pet.breed = breed;
    if (gender !== undefined) pet.gender = gender;
    if (birthDate !== undefined) pet.birthDate = birthDate;
    if (weight !== undefined) pet.weight = weight;
    if (avatar !== undefined) pet.avatar = avatar;
    if (description !== undefined) pet.description = description;
    if (isNeutered !== undefined) pet.isNeutered = isNeutered;

    await pet.save();

    res.json({
      success: true,
      message: '宠物信息更新成功',
      data: {
        pet
      }
    });
  } catch (error) {
    console.error('更新宠物信息错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.delete('/:id', auth, [
  param('id').isMongoId().withMessage('无效的宠物ID')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const pet = await Pet.findOneAndDelete({ 
      _id: req.params.id, 
      userId: req.user 
    });
    
    if (!pet) {
      return res.status(404).json({ 
        success: false, 
        message: '宠物不存在' 
      });
    }

    res.json({
      success: true,
      message: '宠物删除成功'
    });
  } catch (error) {
    console.error('删除宠物错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

module.exports = router;