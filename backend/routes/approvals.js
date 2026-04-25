const express = require('express');
const { ApprovalRequest, ApprovalRecord, ApprovalTemplate, User, sequelize } = require('../models');
const { authenticateToken, requireApprover } = require('../middleware/auth');
const path = require('path');
const fs = require('fs');

const router = express.Router();

const uploadsDir = path.join(__dirname, '../uploads');
if (!fs.existsSync(uploadsDir)) {
  fs.mkdirSync(uploadsDir, { recursive: true });
}

const multer = require('multer');
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    cb(null, uploadsDir);
  },
  filename: (req, file, cb) => {
    const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1E9);
    const ext = path.extname(file.originalname);
    cb(null, uniqueSuffix + ext);
  }
});
const upload = multer({ storage });

const checkIsApprover = (user, request) => {
  if (!request.template || !request.template.approvalSteps) return false;
  
  const steps = request.template.approvalSteps;
  const currentStep = request.currentStep !== undefined ? request.currentStep : 0;
  
  if (!Array.isArray(steps) || currentStep >= steps.length) return false;
  
  const step = steps[currentStep];
  if (!step || !step.approverIds || !Array.isArray(step.approverIds)) return false;
  
  return step.approverIds.includes(user.id);
};

router.get('/my-requests', authenticateToken, async (req, res) => {
  try {
    const { status } = req.query;
    const where = {
      applicantId: req.user.id
    };
    
    if (status) {
      where.status = status;
    }

    const requests = await ApprovalRequest.findAll({
      where,
      include: [
        { model: ApprovalTemplate, as: 'template', attributes: ['id', 'name', 'type'] },
        { model: User, as: 'applicant', attributes: ['id', 'name', 'username'] }
      ],
      order: [['createdAt', 'DESC']]
    });

    res.json(requests);
  } catch (error) {
    console.error('获取我的申请错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/pending-approvals', authenticateToken, requireApprover, async (req, res) => {
  try {
    const { status } = req.query;
    
    const allRequests = await ApprovalRequest.findAll({
      where: status ? { status } : { status: 'pending' },
      include: [
        { model: ApprovalTemplate, as: 'template' },
        { model: User, as: 'applicant', attributes: ['id', 'name', 'username'] }
      ],
      order: [['createdAt', 'DESC']]
    });

    const pendingForMe = allRequests.filter(request => {
      return checkIsApprover(req.user, request);
    });

    res.json(pendingForMe);
  } catch (error) {
    console.error('获取待审批错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/all', authenticateToken, requireApprover, async (req, res) => {
  try {
    const { status } = req.query;
    const where = {};
    
    if (status) {
      where.status = status;
    }

    const requests = await ApprovalRequest.findAll({
      where,
      include: [
        { model: ApprovalTemplate, as: 'template', attributes: ['id', 'name', 'type'] },
        { model: User, as: 'applicant', attributes: ['id', 'name', 'username'] }
      ],
      order: [['createdAt', 'DESC']]
    });

    res.json(requests);
  } catch (error) {
    console.error('获取所有审批错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/:id', authenticateToken, async (req, res) => {
  try {
    const { id } = req.params;
    
    const request = await ApprovalRequest.findByPk(id, {
      include: [
        { model: ApprovalTemplate, as: 'template' },
        { model: User, as: 'applicant', attributes: ['id', 'name', 'username', 'department'] },
        { 
          model: ApprovalRecord, 
          as: 'records',
          include: [
            { model: User, as: 'approver', attributes: ['id', 'name', 'username'] }
          ],
          order: [['createdAt', 'ASC']]
        }
      ]
    });

    if (!request) {
      return res.status(404).json({ message: '审批申请不存在' });
    }

    if (request.applicantId !== req.user.id && !checkIsApprover(req.user, request) && req.user.role !== 'admin') {
      return res.status(403).json({ message: '没有权限查看此审批' });
    }

    res.json(request);
  } catch (error) {
    console.error('获取审批详情错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.post('/', authenticateToken, upload.array('attachments'), async (req, res) => {
  const transaction = await sequelize.transaction();
  
  try {
    const { templateId, title, fields } = req.body;
    const parsedFields = typeof fields === 'string' ? JSON.parse(fields) : fields;

    if (!templateId || !title) {
      await transaction.rollback();
      return res.status(400).json({ message: '模板ID和标题不能为空' });
    }

    const template = await ApprovalTemplate.findByPk(templateId, { transaction });

    if (!template) {
      await transaction.rollback();
      return res.status(404).json({ message: '模板不存在' });
    }

    if (!template.isActive) {
      await transaction.rollback();
      return res.status(400).json({ message: '该模板已禁用' });
    }

    if (template.requireAttachment && (!req.files || req.files.length === 0)) {
      await transaction.rollback();
      return res.status(400).json({ message: '该审批类型需要上传附件' });
    }

    const attachments = req.files ? req.files.map(file => ({
      filename: file.filename,
      originalname: file.originalname,
      path: `/uploads/${file.filename}`,
      size: file.size
    })) : [];

    const request = await ApprovalRequest.create({
      title,
      templateId,
      applicantId: req.user.id,
      fields: parsedFields || {},
      attachments,
      status: 'pending',
      currentStep: 0
    }, { transaction });

    await transaction.commit();

    const fullRequest = await ApprovalRequest.findByPk(request.id, {
      include: [
        { model: ApprovalTemplate, as: 'template' },
        { model: User, as: 'applicant', attributes: ['id', 'name', 'username'] }
      ]
    });

    const io = req.app.get('io');
    if (io) {
      io.emit('approval:created', fullRequest);
    }

    res.status(201).json(fullRequest);
  } catch (error) {
    await transaction.rollback();
    console.error('创建审批申请错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.post('/:id/approve', authenticateToken, requireApprover, async (req, res) => {
  const transaction = await sequelize.transaction();
  
  try {
    const { id } = req.params;
    const { comment } = req.body;

    const request = await ApprovalRequest.findByPk(id, {
      include: [
        { model: ApprovalTemplate, as: 'template' }
      ],
      transaction
    });

    if (!request) {
      await transaction.rollback();
      return res.status(404).json({ message: '审批申请不存在' });
    }

    if (request.status !== 'pending') {
      await transaction.rollback();
      return res.status(400).json({ message: '该审批已完成或已驳回' });
    }

    if (!checkIsApprover(req.user, request)) {
      await transaction.rollback();
      return res.status(403).json({ message: '您不是当前步骤的审批人' });
    }

    await ApprovalRecord.create({
      requestId: id,
      approverId: req.user.id,
      action: 'approve',
      comment,
      step: request.currentStep
    }, { transaction });

    const steps = request.template.approvalSteps;
    const nextStep = request.currentStep + 1;

    let newStatus = request.status;
    let newCurrentStep = nextStep;

    if (nextStep >= steps.length) {
      newStatus = 'completed';
      newCurrentStep = steps.length;
    }

    await request.update({
      currentStep: newCurrentStep,
      status: newStatus
    }, { transaction });

    await transaction.commit();

    const updatedRequest = await ApprovalRequest.findByPk(id, {
      include: [
        { model: ApprovalTemplate, as: 'template' },
        { model: User, as: 'applicant', attributes: ['id', 'name', 'username'] },
        { 
          model: ApprovalRecord, 
          as: 'records',
          include: [
            { model: User, as: 'approver', attributes: ['id', 'name', 'username'] }
          ],
          order: [['createdAt', 'ASC']]
        }
      ]
    });

    const io = req.app.get('io');
    if (io) {
      io.emit('approval:updated', updatedRequest);
    }

    res.json(updatedRequest);
  } catch (error) {
    await transaction.rollback();
    console.error('审批通过错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.post('/:id/reject', authenticateToken, requireApprover, async (req, res) => {
  const transaction = await sequelize.transaction();
  
  try {
    const { id } = req.params;
    const { comment } = req.body;

    const request = await ApprovalRequest.findByPk(id, {
      include: [
        { model: ApprovalTemplate, as: 'template' }
      ],
      transaction
    });

    if (!request) {
      await transaction.rollback();
      return res.status(404).json({ message: '审批申请不存在' });
    }

    if (request.status !== 'pending') {
      await transaction.rollback();
      return res.status(400).json({ message: '该审批已完成或已驳回' });
    }

    if (!checkIsApprover(req.user, request)) {
      await transaction.rollback();
      return res.status(403).json({ message: '您不是当前步骤的审批人' });
    }

    await ApprovalRecord.create({
      requestId: id,
      approverId: req.user.id,
      action: 'reject',
      comment,
      step: request.currentStep
    }, { transaction });

    await request.update({
      status: 'rejected'
    }, { transaction });

    await transaction.commit();

    const updatedRequest = await ApprovalRequest.findByPk(id, {
      include: [
        { model: ApprovalTemplate, as: 'template' },
        { model: User, as: 'applicant', attributes: ['id', 'name', 'username'] },
        { 
          model: ApprovalRecord, 
          as: 'records',
          include: [
            { model: User, as: 'approver', attributes: ['id', 'name', 'username'] }
          ],
          order: [['createdAt', 'ASC']]
        }
      ]
    });

    const io = req.app.get('io');
    if (io) {
      io.emit('approval:updated', updatedRequest);
    }

    res.json(updatedRequest);
  } catch (error) {
    await transaction.rollback();
    console.error('驳回审批错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

module.exports = router;
