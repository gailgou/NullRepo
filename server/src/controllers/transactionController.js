const Transaction = require('../models/Transaction');
const Ledger = require('../models/Ledger');
const Category = require('../models/Category');
const { validationResult } = require('express-validator');

const getTransactions = async (req, res, next) => {
  try {
    const { ledgerId } = req.params;
    const { 
      page = 1, 
      limit = 20, 
      type, 
      categoryId, 
      startDate, 
      endDate,
      minAmount,
      maxAmount,
      keyword
    } = req.query;

    const query = {
      ledgerId: ledgerId,
      status: 'active'
    };

    if (type) {
      query.type = type;
    }

    if (categoryId) {
      query.categoryId = categoryId;
    }

    if (startDate || endDate) {
      query.transactionDate = {};
      if (startDate) {
        query.transactionDate.$gte = new Date(startDate);
      }
      if (endDate) {
        query.transactionDate.$lte = new Date(endDate);
      }
    }

    if (minAmount !== undefined || maxAmount !== undefined) {
      query.amount = {};
      if (minAmount !== undefined) {
        query.amount.$gte = parseFloat(minAmount);
      }
      if (maxAmount !== undefined) {
        query.amount.$lte = parseFloat(maxAmount);
      }
    }

    if (keyword) {
      query.$or = [
        { description: { $regex: keyword, $options: 'i' } },
        { remark: { $regex: keyword, $options: 'i' } },
        { location: { $regex: keyword, $options: 'i' } }
      ];
    }

    const options = {
      page: parseInt(page),
      limit: parseInt(limit),
      sort: { transactionDate: -1, createdAt: -1 }
    };

    const totalCount = await Transaction.countDocuments(query);
    const totalPages = Math.ceil(totalCount / options.limit);

    const transactions = await Transaction.find(query)
      .populate('categoryId', 'name icon color type')
      .populate('userId', 'username avatar nickname')
      .sort(options.sort)
      .skip((options.page - 1) * options.limit)
      .limit(options.limit);

    const stats = await Transaction.aggregate([
      { $match: query },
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

    res.json({
      success: true,
      data: {
        transactions,
        pagination: {
          page: options.page,
          limit: options.limit,
          totalCount,
          totalPages,
          hasNext: options.page < totalPages,
          hasPrev: options.page > 1
        },
        summary: {
          income: incomeStats.totalAmount,
          expense: expenseStats.totalAmount,
          balance: incomeStats.totalAmount - expenseStats.totalAmount,
          count: incomeStats.count + expenseStats.count
        }
      }
    });
  } catch (error) {
    next(error);
  }
};

const getTransactionById = async (req, res, next) => {
  try {
    const { ledgerId, transactionId } = req.params;

    const transaction = await Transaction.findOne({
      _id: transactionId,
      ledgerId: ledgerId,
      status: 'active'
    })
    .populate('categoryId', 'name icon color type')
    .populate('userId', 'username avatar nickname');

    if (!transaction) {
      return res.status(404).json({
        success: false,
        message: '交易记录不存在'
      });
    }

    res.json({
      success: true,
      data: {
        transaction
      }
    });
  } catch (error) {
    next(error);
  }
};

const createTransaction = async (req, res, next) => {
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
    const { ledgerId } = req.params;
    const { categoryId, amount, type, transactionDate, description, remark, images, location, tags } = req.body;

    const category = await Category.findOne({
      _id: categoryId,
      ledgerId: ledgerId,
      isEnabled: true
    });

    if (!category) {
      return res.status(404).json({
        success: false,
        message: '分类不存在或已禁用'
      });
    }

    if (category.type !== type) {
      return res.status(400).json({
        success: false,
        message: '分类类型与交易类型不匹配'
      });
    }

    const transaction = new Transaction({
      ledgerId,
      categoryId,
      amount: parseFloat(amount),
      type,
      transactionDate: transactionDate ? new Date(transactionDate) : new Date(),
      description: description || '',
      remark: remark || '',
      images: images || [],
      location: location || '',
      tags: tags || [],
      userId
    });

    await transaction.save();

    const updateAmount = parseFloat(amount);
    const updateField = type === 'income' ? 'stats.totalIncome' : 'stats.totalExpense';

    await Ledger.findByIdAndUpdate(ledgerId, {
      $inc: {
        [updateField]: updateAmount,
        'stats.transactionCount': 1
      }
    });

    const populatedTransaction = await Transaction.findById(transaction._id)
      .populate('categoryId', 'name icon color type')
      .populate('userId', 'username avatar nickname');

    res.status(201).json({
      success: true,
      message: '记账成功',
      data: {
        transaction: populatedTransaction
      }
    });
  } catch (error) {
    next(error);
  }
};

const updateTransaction = async (req, res, next) => {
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

    const { ledgerId, transactionId } = req.params;
    const { categoryId, amount, type, transactionDate, description, remark, images, location, tags } = req.body;

    const transaction = await Transaction.findOne({
      _id: transactionId,
      ledgerId: ledgerId,
      status: 'active'
    });

    if (!transaction) {
      return res.status(404).json({
        success: false,
        message: '交易记录不存在'
      });
    }

    if (categoryId && categoryId !== transaction.categoryId.toString()) {
      const category = await Category.findOne({
        _id: categoryId,
        ledgerId: ledgerId,
        isEnabled: true
      });

      if (!category) {
        return res.status(404).json({
          success: false,
          message: '分类不存在或已禁用'
        });
      }

      if (type && category.type !== type) {
        return res.status(400).json({
          success: false,
          message: '分类类型与交易类型不匹配'
        });
      }
    }

    const oldAmount = transaction.amount;
    const oldType = transaction.type;

    const updateData = {};
    if (categoryId !== undefined) updateData.categoryId = categoryId;
    if (amount !== undefined) updateData.amount = parseFloat(amount);
    if (type !== undefined) updateData.type = type;
    if (transactionDate !== undefined) updateData.transactionDate = new Date(transactionDate);
    if (description !== undefined) updateData.description = description;
    if (remark !== undefined) updateData.remark = remark;
    if (images !== undefined) updateData.images = images;
    if (location !== undefined) updateData.location = location;
    if (tags !== undefined) updateData.tags = tags;

    const oldUpdateField = oldType === 'income' ? 'stats.totalIncome' : 'stats.totalExpense';
    const newType = type || oldType;
    const newAmount = amount !== undefined ? parseFloat(amount) : oldAmount;
    const newUpdateField = newType === 'income' ? 'stats.totalIncome' : 'stats.totalExpense';

    const ledgerUpdate = {};
    if (oldType === newType) {
      const difference = newAmount - oldAmount;
      ledgerUpdate[oldUpdateField] = difference;
    } else {
      ledgerUpdate[oldUpdateField] = -oldAmount;
      ledgerUpdate[newUpdateField] = newAmount;
    }

    const updatedTransaction = await Transaction.findByIdAndUpdate(
      transactionId,
      updateData,
      { new: true, runValidators: true }
    )
    .populate('categoryId', 'name icon color type')
    .populate('userId', 'username avatar nickname');

    await Ledger.findByIdAndUpdate(ledgerId, {
      $inc: ledgerUpdate
    });

    res.json({
      success: true,
      message: '交易记录更新成功',
      data: {
        transaction: updatedTransaction
      }
    });
  } catch (error) {
    next(error);
  }
};

const deleteTransaction = async (req, res, next) => {
  try {
    const { ledgerId, transactionId } = req.params;

    const transaction = await Transaction.findOne({
      _id: transactionId,
      ledgerId: ledgerId,
      status: 'active'
    });

    if (!transaction) {
      return res.status(404).json({
        success: false,
        message: '交易记录不存在'
      });
    }

    const updateField = transaction.type === 'income' ? 'stats.totalIncome' : 'stats.totalExpense';

    transaction.status = 'deleted';
    await transaction.save();

    await Ledger.findByIdAndUpdate(ledgerId, {
      $inc: {
        [updateField]: -transaction.amount,
        'stats.transactionCount': -1
      }
    });

    res.json({
      success: true,
      message: '交易记录已删除'
    });
  } catch (error) {
    next(error);
  }
};

const getDailySummary = async (req, res, next) => {
  try {
    const { ledgerId } = req.params;
    const { startDate, endDate } = req.query;

    const defaultEndDate = new Date();
    const defaultStartDate = new Date();
    defaultStartDate.setDate(defaultStartDate.getDate() - 30);

    const start = startDate ? new Date(startDate) : defaultStartDate;
    const end = endDate ? new Date(endDate) : defaultEndDate;

    const summary = await Transaction.getDailySummary(ledgerId, start, end);

    res.json({
      success: true,
      data: {
        summary,
        startDate: start,
        endDate: end
      }
    });
  } catch (error) {
    next(error);
  }
};

const getCategorySummary = async (req, res, next) => {
  try {
    const { ledgerId } = req.params;
    const { startDate, endDate, type = 'expense' } = req.query;

    const defaultEndDate = new Date();
    const defaultStartDate = new Date();
    defaultStartDate.setMonth(defaultStartDate.getMonth() - 1);

    const start = startDate ? new Date(startDate) : defaultStartDate;
    const end = endDate ? new Date(endDate) : defaultEndDate;

    const summary = await Transaction.getCategorySummary(ledgerId, start, end, type);

    res.json({
      success: true,
      data: {
        summary,
        type,
        startDate: start,
        endDate: end
      }
    });
  } catch (error) {
    next(error);
  }
};

module.exports = {
  getTransactions,
  getTransactionById,
  createTransaction,
  updateTransaction,
  deleteTransaction,
  getDailySummary,
  getCategorySummary
};
