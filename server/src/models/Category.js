const mongoose = require('mongoose');

const categorySchema = new mongoose.Schema({
  name: {
    type: String,
    required: [true, '分类名称不能为空'],
    trim: true,
    maxlength: [50, '分类名称最多50个字符']
  },
  type: {
    type: String,
    required: [true, '必须指定收支类型'],
    enum: ['income', 'expense']
  },
  icon: {
    type: String,
    default: 'tag'
  },
  color: {
    type: String,
    default: '#6b7280'
  },
  sortOrder: {
    type: Number,
    default: 0
  },
  isSystem: {
    type: Boolean,
    default: false
  },
  isEnabled: {
    type: Boolean,
    default: true
  },
  ledgerId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Ledger',
    required: [true, '分类必须属于某个账本']
  },
  userId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: [true, '分类必须有创建者']
  },
  parentId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Category',
    default: null
  }
}, {
  timestamps: true,
  toJSON: { virtuals: true },
  toObject: { virtuals: true }
});

categorySchema.index({ ledgerId: 1, type: 1, isEnabled: 1 });
categorySchema.index({ ledgerId: 1, name: 1, type: 1 }, { unique: true });
categorySchema.index({ ledgerId: 1, sortOrder: 1 });

categorySchema.statics.getDefaultCategories = function(ledgerId, userId) {
  const incomeCategories = [
    { name: '工资', icon: 'salary', color: '#10b981', type: 'income' },
    { name: '奖金', icon: 'bonus', color: '#059669', type: 'income' },
    { name: '投资收益', icon: 'investment', color: '#34d399', type: 'income' },
    { name: '兼职收入', icon: 'side', color: '#6ee7b7', type: 'income' },
    { name: '其他收入', icon: 'other', color: '#a7f3d0', type: 'income' }
  ];

  const expenseCategories = [
    { name: '餐饮', icon: 'food', color: '#ef4444', type: 'expense' },
    { name: '交通', icon: 'transport', color: '#f97316', type: 'expense' },
    { name: '购物', icon: 'shopping', color: '#f59e0b', type: 'expense' },
    { name: '娱乐', icon: 'entertainment', color: '#eab308', type: 'expense' },
    { name: '医疗', icon: 'medical', color: '#84cc16', type: 'expense' },
    { name: '教育', icon: 'education', color: '#22c55e', type: 'expense' },
    { name: '住房', icon: 'house', color: '#14b8a6', type: 'expense' },
    { name: '通讯', icon: 'communication', color: '#06b6d4', type: 'expense' },
    { name: '日用', icon: 'daily', color: '#0ea5e9', type: 'expense' },
    { name: '其他支出', icon: 'other', color: '#3b82f6', type: 'expense' }
  ];

  const allCategories = [...incomeCategories, ...expenseCategories];
  return allCategories.map(cat => ({
    ...cat,
    ledgerId,
    userId,
    isSystem: true,
    isEnabled: true
  }));
};

module.exports = mongoose.model('Category', categorySchema);
