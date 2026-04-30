const Category = require('../models/Category');
const Transaction = require('../models/Transaction');
const { validationResult } = require('express-validator');

const getCategories = async (req, res, next) => {
  try {
    const ledgerId = req.params.ledgerId;
    const { type, isEnabled } = req.query;

    const query = { ledgerId };
    
    if (type) {
      query.type = type;
    }
    
    if (isEnabled !== undefined) {
      query.isEnabled = isEnabled === 'true';
    }

    const categories = await Category.find(query)
      .sort({ sortOrder: 1, createdAt: 1 });

    const incomeCategories = categories.filter(c => c.type === 'income');
    const expenseCategories = categories.filter(c => c.type === 'expense');

    res.json({
      success: true,
      data: {
        categories,
        incomeCategories,
        expenseCategories,
        byType: {
          income: incomeCategories,
          expense: expenseCategories
        }
      }
    });
  } catch (error) {
    next(error);
  }
};

const getCategoryById = async (req, res, next) => {
  try {
    const { ledgerId, categoryId } = req.params;

    const category = await Category.findOne({
      _id: categoryId,
      ledgerId: ledgerId
    });

    if (!category) {
      return res.status(404).json({
        success: false,
        message: '分类不存在'
      });
    }

    res.json({
      success: true,
      data: {
        category
      }
    });
  } catch (error) {
    next(error);
  }
};

const createCategory = async (req, res, next) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({
        success: false,
        message: '输入验证失败',
        errors: errors.array().map(err => ({
          field: err.param,
          message: err.msg
        }))
      });
    }

    const userId = req.session.userId;
    const ledgerId = req.params.ledgerId;
    const { name, type, icon, color, sortOrder, parentId } = req.body;

    const existingCategory = await Category.findOne({
      ledgerId,
      name,
      type
    });

    if (existingCategory) {
      return res.status(409).json({
        success: false,
        message: '该名称的分类已存在',
        field: 'name'
      });
    }

    const category = new Category({
      name,
      type,
      icon: icon || 'tag',
      color: color || '#6b7280',
      sortOrder: sortOrder || 0,
      ledgerId,
      userId,
      parentId: parentId || null,
      isSystem: false,
      isEnabled: true
    });

    await category.save();

    res.status(201).json({
      success: true,
      message: '分类创建成功',
      data: {
        category
      }
    });
  } catch (error) {
    next(error);
  }
};

const updateCategory = async (req, res, next) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({
        success: false,
        message: '输入验证失败',
        errors: errors.array().map(err => ({
          field: err.param,
          message: err.msg
        }))
      });
    }

    const { ledgerId, categoryId } = req.params;
    const { name, icon, color, sortOrder, isEnabled, parentId } = req.body;

    const category = await Category.findOne({
      _id: categoryId,
      ledgerId: ledgerId
    });

    if (!category) {
      return res.status(404).json({
        success: false,
        message: '分类不存在'
      });
    }

    if (name && name !== category.name) {
      const existingCategory = await Category.findOne({
        ledgerId,
        name,
        type: category.type
      });

      if (existingCategory) {
        return res.status(409).json({
          success: false,
          message: '该名称的分类已存在',
          field: 'name'
        });
      }
    }

    const updateData = {};
    if (name !== undefined) updateData.name = name;
    if (icon !== undefined) updateData.icon = icon;
    if (color !== undefined) updateData.color = color;
    if (sortOrder !== undefined) updateData.sortOrder = sortOrder;
    if (isEnabled !== undefined) updateData.isEnabled = isEnabled;
    if (parentId !== undefined) updateData.parentId = parentId;

    const updatedCategory = await Category.findByIdAndUpdate(
      categoryId,
      updateData,
      { new: true, runValidators: true }
    );

    res.json({
      success: true,
      message: '分类更新成功',
      data: {
        category: updatedCategory
      }
    });
  } catch (error) {
    next(error);
  }
};

const deleteCategory = async (req, res, next) => {
  try {
    const { ledgerId, categoryId } = req.params;

    const category = await Category.findOne({
      _id: categoryId,
      ledgerId: ledgerId
    });

    if (!category) {
      return res.status(404).json({
        success: false,
        message: '分类不存在'
      });
    }

    if (category.isSystem) {
      return res.status(403).json({
        success: false,
        message: '系统分类不能删除'
      });
    }

    const transactionCount = await Transaction.countDocuments({
      categoryId: categoryId,
      status: 'active'
    });

    if (transactionCount > 0) {
      return res.status(400).json({
        success: false,
        message: `该分类下有 ${transactionCount} 条交易记录，无法删除`,
        transactionCount
      });
    }

    await Category.findByIdAndDelete(categoryId);

    res.json({
      success: true,
      message: '分类删除成功'
    });
  } catch (error) {
    next(error);
  }
};

const batchUpdateSortOrder = async (req, res, next) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({
        success: false,
        message: '输入验证失败',
        errors: errors.array().map(err => ({
          field: err.param,
          message: err.msg
        }))
      });
    }

    const ledgerId = req.params.ledgerId;
    const { categories } = req.body;

    const bulkOperations = categories.map(cat => ({
      updateOne: {
        filter: { _id: cat.id, ledgerId: ledgerId },
        update: { $set: { sortOrder: cat.sortOrder } }
      }
    }));

    await Category.bulkWrite(bulkOperations);

    res.json({
      success: true,
      message: '排序更新成功'
    });
  } catch (error) {
    next(error);
  }
};

module.exports = {
  getCategories,
  getCategoryById,
  createCategory,
  updateCategory,
  deleteCategory,
  batchUpdateSortOrder
};
