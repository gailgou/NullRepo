const Ledger = require('../models/Ledger');
const Category = require('../models/Category');
const Transaction = require('../models/Transaction');
const Collaboration = require('../models/Collaboration');
const { validationResult } = require('express-validator');

const getLedgers = async (req, res, next) => {
  try {
    const userId = req.session.userId;
    const { isArchived = false } = req.query;

    const ownedLedgers = await Ledger.find({
      ownerId: userId,
      isArchived: isArchived === 'true'
    }).sort({ isDefault: -1, createdAt: -1 });

    const collaborations = await Collaboration.find({
      userId: userId,
      status: 'accepted'
    }).populate('ledgerId');

    const collaboratedLedgers = collaborations
      .filter(c => c.ledgerId && c.ledgerId.isArchived === (isArchived === 'true'))
      .map(c => ({
        ...c.ledgerId.toObject(),
        isCollaborated: true,
        userPermission: c.permission
      }));

    const ledgers = [
      ...ownedLedgers.map(l => ({
        ...l.toObject(),
        isOwner: true,
        userPermission: 'owner'
      })),
      ...collaboratedLedgers
    ];

    res.json({
      success: true,
      data: {
        ledgers,
        ownedCount: ownedLedgers.length,
        collaboratedCount: collaboratedLedgers.length
      }
    });
  } catch (error) {
    next(error);
  }
};

const getLedgerById = async (req, res, next) => {
  try {
    const ledger = req.ledger;
    const userPermission = req.userPermission;
    const isOwner = userPermission === 'owner';

    const ledgerData = ledger.toObject();
    ledgerData.isOwner = isOwner;
    ledgerData.userPermission = userPermission;

    const collaborators = await Collaboration.find({
      ledgerId: ledger._id,
      status: 'accepted'
    }).populate('userId', 'username email avatar nickname')
      .populate('inviterId', 'username email avatar');

    ledgerData.collaborators = collaborators;

    res.json({
      success: true,
      data: {
        ledger: ledgerData
      }
    });
  } catch (error) {
    next(error);
  }
};

const createLedger = async (req, res, next) => {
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
    const { name, description, icon, color, type, currency, isDefault } = req.body;

    if (isDefault) {
      await Ledger.updateMany(
        { ownerId: userId, isDefault: true },
        { isDefault: false }
      );
    }

    const ledger = new Ledger({
      name,
      description: description || '',
      icon: icon || 'wallet',
      color: color || '#3b82f6',
      type: type || 'personal',
      currency: currency || 'CNY',
      ownerId: userId,
      isDefault: isDefault || false
    });

    await ledger.save();

    const defaultCategories = Category.getDefaultCategories(ledger._id, userId);
    await Category.insertMany(defaultCategories);

    const ledgerData = ledger.toObject();
    ledgerData.isOwner = true;
    ledgerData.userPermission = 'owner';

    res.status(201).json({
      success: true,
      message: '账本创建成功',
      data: {
        ledger: ledgerData
      }
    });
  } catch (error) {
    next(error);
  }
};

const updateLedger = async (req, res, next) => {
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
    const { name, description, icon, color, type, currency, isDefault, isArchived } = req.body;

    const ledger = await Ledger.findOne({
      _id: ledgerId,
      ownerId: userId
    });

    if (!ledger) {
      return res.status(404).json({
        success: false,
        message: '账本不存在或您没有权限编辑'
      });
    }

    if (isDefault && !ledger.isDefault) {
      await Ledger.updateMany(
        { ownerId: userId, isDefault: true },
        { isDefault: false }
      );
    }

    const updateData = {};
    if (name !== undefined) updateData.name = name;
    if (description !== undefined) updateData.description = description;
    if (icon !== undefined) updateData.icon = icon;
    if (color !== undefined) updateData.color = color;
    if (type !== undefined) updateData.type = type;
    if (currency !== undefined) updateData.currency = currency;
    if (isDefault !== undefined) updateData.isDefault = isDefault;
    if (isArchived !== undefined) updateData.isArchived = isArchived;

    const updatedLedger = await Ledger.findByIdAndUpdate(
      ledgerId,
      updateData,
      { new: true, runValidators: true }
    );

    const ledgerData = updatedLedger.toObject();
    ledgerData.isOwner = true;
    ledgerData.userPermission = 'owner';

    res.json({
      success: true,
      message: '账本更新成功',
      data: {
        ledger: ledgerData
      }
    });
  } catch (error) {
    next(error);
  }
};

const deleteLedger = async (req, res, next) => {
  try {
    const userId = req.session.userId;
    const ledgerId = req.params.ledgerId;

    const ledger = await Ledger.findOne({
      _id: ledgerId,
      ownerId: userId
    });

    if (!ledger) {
      return res.status(404).json({
        success: false,
        message: '账本不存在或您没有权限删除'
      });
    }

    await Transaction.deleteMany({ ledgerId: ledgerId });
    await Category.deleteMany({ ledgerId: ledgerId });
    await Collaboration.deleteMany({ ledgerId: ledgerId });
    await Ledger.findByIdAndDelete(ledgerId);

    res.json({
      success: true,
      message: '账本删除成功'
    });
  } catch (error) {
    next(error);
  }
};

const setDefaultLedger = async (req, res, next) => {
  try {
    const userId = req.session.userId;
    const ledgerId = req.params.ledgerId;

    const ledger = await Ledger.findOne({
      _id: ledgerId,
      ownerId: userId
    });

    if (!ledger) {
      return res.status(404).json({
        success: false,
        message: '账本不存在或您没有权限'
      });
    }

    await Ledger.updateMany(
      { ownerId: userId, isDefault: true },
      { isDefault: false }
    );

    ledger.isDefault = true;
    await ledger.save();

    res.json({
      success: true,
      message: '已设置为默认账本',
      data: {
        ledger
      }
    });
  } catch (error) {
    next(error);
  }
};

const getLedgerStats = async (req, res, next) => {
  try {
    const ledger = req.ledger;
    const { startDate, endDate } = req.query;

    let matchQuery = {
      ledgerId: ledger._id,
      status: 'active'
    };

    if (startDate || endDate) {
      matchQuery.transactionDate = {};
      if (startDate) {
        matchQuery.transactionDate.$gte = new Date(startDate);
      }
      if (endDate) {
        matchQuery.transactionDate.$lte = new Date(endDate);
      }
    }

    const stats = await Transaction.aggregate([
      { $match: matchQuery },
      {
        $group: {
          _id: '$type',
          totalAmount: { $sum: '$amount' },
          count: { $sum: 1 }
        }
      }
    ]);

    const incomeStats = stats.find(s => s._id === 'income') || { totalAmount: 0, count: 0 };
    const expenseStats = stats.find(s => s._id === 'expense') || { totalAmount: 0, count: 0 };

    const categoryStats = await Transaction.getCategorySummary(
      ledger._id,
      startDate ? new Date(startDate) : new Date(0),
      endDate ? new Date(endDate) : new Date()
    );

    res.json({
      success: true,
      data: {
        income: incomeStats.totalAmount,
        expense: expenseStats.totalAmount,
        balance: incomeStats.totalAmount - expenseStats.totalAmount,
        transactionCount: incomeStats.count + expenseStats.count,
        categoryStats
      }
    });
  } catch (error) {
    next(error);
  }
};

module.exports = {
  getLedgers,
  getLedgerById,
  createLedger,
  updateLedger,
  deleteLedger,
  setDefaultLedger,
  getLedgerStats
};
