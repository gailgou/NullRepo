const express = require('express');
const { ApprovalTemplate } = require('../models');
const { authenticateToken, requireAdmin } = require('../middleware/auth');

const router = express.Router();

router.get('/', authenticateToken, async (req, res) => {
  try {
    const { isActive } = req.query;
    const where = {};
    
    if (isActive !== undefined) {
      where.isActive = isActive === 'true';
    }

    const templates = await ApprovalTemplate.findAll({
      where,
      order: [['createdAt', 'DESC']]
    });

    res.json(templates);
  } catch (error) {
    console.error('获取模板列表错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.get('/:id', authenticateToken, async (req, res) => {
  try {
    const { id } = req.params;
    const template = await ApprovalTemplate.findByPk(id);

    if (!template) {
      return res.status(404).json({ message: '模板不存在' });
    }

    res.json(template);
  } catch (error) {
    console.error('获取模板详情错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.post('/', authenticateToken, requireAdmin, async (req, res) => {
  try {
    const { name, type, description, requireAttachment, fields, approvalSteps } = req.body;

    if (!name || !type) {
      return res.status(400).json({ message: '模板名称和类型不能为空' });
    }

    if (!approvalSteps || approvalSteps.length === 0) {
      return res.status(400).json({ message: '至少需要配置一个审批步骤' });
    }

    const template = await ApprovalTemplate.create({
      name,
      type,
      description,
      requireAttachment: requireAttachment || false,
      fields: fields || [],
      approvalSteps,
      isActive: true
    });

    res.status(201).json(template);
  } catch (error) {
    console.error('创建模板错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.put('/:id', authenticateToken, requireAdmin, async (req, res) => {
  try {
    const { id } = req.params;
    const { name, type, description, requireAttachment, fields, approvalSteps, isActive } = req.body;

    const template = await ApprovalTemplate.findByPk(id);

    if (!template) {
      return res.status(404).json({ message: '模板不存在' });
    }

    const updateData = {};
    if (name !== undefined) updateData.name = name;
    if (type !== undefined) updateData.type = type;
    if (description !== undefined) updateData.description = description;
    if (requireAttachment !== undefined) updateData.requireAttachment = requireAttachment;
    if (fields !== undefined) updateData.fields = fields;
    if (approvalSteps !== undefined) updateData.approvalSteps = approvalSteps;
    if (isActive !== undefined) updateData.isActive = isActive;

    await template.update(updateData);

    res.json(template);
  } catch (error) {
    console.error('更新模板错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

router.delete('/:id', authenticateToken, requireAdmin, async (req, res) => {
  try {
    const { id } = req.params;
    const template = await ApprovalTemplate.findByPk(id);

    if (!template) {
      return res.status(404).json({ message: '模板不存在' });
    }

    await template.destroy();

    res.json({ message: '模板已删除' });
  } catch (error) {
    console.error('删除模板错误:', error);
    res.status(500).json({ message: '服务器错误' });
  }
});

module.exports = router;
