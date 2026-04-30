const mongoose = require('mongoose');

const ledgerSchema = new mongoose.Schema({
  name: {
    type: String,
    required: [true, '账本名称不能为空'],
    trim: true,
    maxlength: [100, '账本名称最多100个字符']
  },
  description: {
    type: String,
    trim: true,
    maxlength: [500, '描述最多500个字符'],
    default: ''
  },
  icon: {
    type: String,
    default: 'wallet'
  },
  color: {
    type: String,
    default: '#3b82f6'
  },
  type: {
    type: String,
    enum: ['personal', 'family', 'business', 'investment', 'other'],
    default: 'personal'
  },
  ownerId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: [true, '账本必须有拥有者']
  },
  currency: {
    type: String,
    default: 'CNY'
  },
  isDefault: {
    type: Boolean,
    default: false
  },
  isArchived: {
    type: Boolean,
    default: false
  },
  settings: {
    allowNegativeBalance: {
      type: Boolean,
      default: false
    },
    showDecimal: {
      type: Boolean,
      default: true
    }
  },
  stats: {
    totalIncome: {
      type: Number,
      default: 0
    },
    totalExpense: {
      type: Number,
      default: 0
    },
    transactionCount: {
      type: Number,
      default: 0
    }
  }
}, {
  timestamps: true,
  toJSON: { virtuals: true },
  toObject: { virtuals: true }
});

ledgerSchema.index({ ownerId: 1, isArchived: 1 });
ledgerSchema.index({ ownerId: 1, name: 1 });

ledgerSchema.virtual('balance').get(function() {
  return this.stats.totalIncome - this.stats.totalExpense;
});

ledgerSchema.virtual('collaborations', {
  ref: 'Collaboration',
  localField: '_id',
  foreignField: 'ledgerId',
  justOne: false
});

module.exports = mongoose.model('Ledger', ledgerSchema);
