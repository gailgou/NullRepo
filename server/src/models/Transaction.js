const mongoose = require('mongoose');

const transactionSchema = new mongoose.Schema({
  ledgerId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Ledger',
    required: [true, '交易必须属于某个账本']
  },
  categoryId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Category',
    required: [true, '交易必须指定分类']
  },
  amount: {
    type: Number,
    required: [true, '交易金额不能为空'],
    min: [0.01, '金额必须大于0']
  },
  type: {
    type: String,
    required: [true, '必须指定收支类型'],
    enum: ['income', 'expense']
  },
  transactionDate: {
    type: Date,
    required: [true, '交易日期不能为空'],
    default: Date.now
  },
  description: {
    type: String,
    trim: true,
    maxlength: [500, '描述最多500个字符'],
    default: ''
  },
  remark: {
    type: String,
    trim: true,
    maxlength: [200, '备注最多200个字符'],
    default: ''
  },
  userId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: [true, '交易必须有创建者']
  },
  images: [{
    type: String,
    default: []
  }],
  location: {
    type: String,
    default: ''
  },
  status: {
    type: String,
    enum: ['active', 'deleted'],
    default: 'active'
  },
  tags: [{
    type: String,
    default: []
  }]
}, {
  timestamps: true,
  toJSON: { virtuals: true },
  toObject: { virtuals: true }
});

transactionSchema.index({ ledgerId: 1, transactionDate: -1 });
transactionSchema.index({ ledgerId: 1, categoryId: 1 });
transactionSchema.index({ ledgerId: 1, type: 1 });
transactionSchema.index({ ledgerId: 1, status: 1 });
transactionSchema.index({ ledgerId: 1, userId: 1 });
transactionSchema.index({ transactionDate: 1 });

transactionSchema.statics.getDailySummary = async function(ledgerId, startDate, endDate) {
  return this.aggregate([
    {
      $match: {
        ledgerId: new mongoose.Types.ObjectId(ledgerId),
        status: 'active',
        transactionDate: {
          $gte: startDate,
          $lte: endDate
        }
      }
    },
    {
      $group: {
        _id: {
          $dateToString: { format: '%Y-%m-%d', date: '$transactionDate' }
        },
        totalIncome: {
          $sum: { $cond: [{ $eq: ['$type', 'income'] }, '$amount', 0] }
        },
        totalExpense: {
          $sum: { $cond: [{ $eq: ['$type', 'expense'] }, '$amount', 0] }
        },
        count: { $sum: 1 }
      }
    },
    {
      $sort: { _id: 1 }
    }
  ]);
};

transactionSchema.statics.getCategorySummary = async function(ledgerId, startDate, endDate, type = 'expense') {
  return this.aggregate([
    {
      $match: {
        ledgerId: new mongoose.Types.ObjectId(ledgerId),
        status: 'active',
        type: type,
        transactionDate: {
          $gte: startDate,
          $lte: endDate
        }
      }
    },
    {
      $group: {
        _id: '$categoryId',
        totalAmount: { $sum: '$amount' },
        count: { $sum: 1 }
      }
    },
    {
      $lookup: {
        from: 'categories',
        localField: '_id',
        foreignField: '_id',
        as: 'category'
      }
    },
    {
      $unwind: '$category'
    },
    {
      $project: {
        _id: 1,
        categoryName: '$category.name',
        categoryIcon: '$category.icon',
        categoryColor: '$category.color',
        totalAmount: 1,
        count: 1
      }
    },
    {
      $sort: { totalAmount: -1 }
    }
  ]);
};

module.exports = mongoose.model('Transaction', transactionSchema);
