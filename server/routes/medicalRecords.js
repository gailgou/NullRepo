const express = require('express');
const router = express.Router();
const { body, validationResult, param, query } = require('express-validator');
const MedicalRecord = require('../models/MedicalRecord');
const auth = require('../middleware/auth');

router.get('/', auth, [
  query('petId').optional().isMongoId().withMessage('无效的宠物ID')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const { petId } = req.query;
    let query = { userId: req.user };

    if (petId) {
      query.petId = petId;
    }

    const records = await MedicalRecord.find(query)
      .populate('petId', 'name species avatar')
      .sort({ visitDate: -1 });

    res.json({
      success: true,
      data: {
        records
      }
    });
  } catch (error) {
    console.error('获取就医记录错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.get('/:id', auth, [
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

    const record = await MedicalRecord.findOne({ 
      _id: req.params.id, 
      userId: req.user 
    }).populate('petId', 'name species avatar');
    
    if (!record) {
      return res.status(404).json({ 
        success: false, 
        message: '就医记录不存在' 
      });
    }

    res.json({
      success: true,
      data: {
        record
      }
    });
  } catch (error) {
    console.error('获取就医记录错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.post('/', auth, [
  body('petId').isMongoId().withMessage('无效的宠物ID'),
  body('visitDate').isISO8601().withMessage('请输入有效的就诊日期')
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
      visitDate, 
      hospital, 
      doctor, 
      visitType,
      symptoms,
      diagnosis,
      treatment,
      medications,
      labResults,
      images,
      cost,
      nextVisitDate,
      notes
    } = req.body;

    const record = new MedicalRecord({
      userId: req.user,
      petId,
      visitDate,
      hospital,
      doctor,
      visitType: visitType || '常规检查',
      symptoms,
      diagnosis,
      treatment,
      medications: medications || [],
      labResults: labResults || [],
      images: images || [],
      cost: cost || 0,
      nextVisitDate,
      notes
    });

    await record.save();

    res.status(201).json({
      success: true,
      message: '就医记录添加成功',
      data: {
        record
      }
    });
  } catch (error) {
    console.error('添加就医记录错误:', error);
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

    const { 
      visitDate, 
      hospital, 
      doctor, 
      visitType,
      symptoms,
      diagnosis,
      treatment,
      medications,
      labResults,
      images,
      cost,
      nextVisitDate,
      notes
    } = req.body;

    const record = await MedicalRecord.findOne({ 
      _id: req.params.id, 
      userId: req.user 
    });
    
    if (!record) {
      return res.status(404).json({ 
        success: false, 
        message: '就医记录不存在' 
      });
    }

    if (visitDate !== undefined) record.visitDate = visitDate;
    if (hospital !== undefined) record.hospital = hospital;
    if (doctor !== undefined) record.doctor = doctor;
    if (visitType !== undefined) record.visitType = visitType;
    if (symptoms !== undefined) record.symptoms = symptoms;
    if (diagnosis !== undefined) record.diagnosis = diagnosis;
    if (treatment !== undefined) record.treatment = treatment;
    if (medications !== undefined) record.medications = medications;
    if (labResults !== undefined) record.labResults = labResults;
    if (images !== undefined) record.images = images;
    if (cost !== undefined) record.cost = cost;
    if (nextVisitDate !== undefined) record.nextVisitDate = nextVisitDate;
    if (notes !== undefined) record.notes = notes;

    await record.save();

    res.json({
      success: true,
      message: '就医记录更新成功',
      data: {
        record
      }
    });
  } catch (error) {
    console.error('更新就医记录错误:', error);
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

    const record = await MedicalRecord.findOneAndDelete({ 
      _id: req.params.id, 
      userId: req.user 
    });
    
    if (!record) {
      return res.status(404).json({ 
        success: false, 
        message: '就医记录不存在' 
      });
    }

    res.json({
      success: true,
      message: '就医记录删除成功'
    });
  } catch (error) {
    console.error('删除就医记录错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

module.exports = router;