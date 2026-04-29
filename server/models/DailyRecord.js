const mongoose = require('mongoose');

const dailyRecordSchema = new mongoose.Schema({
  userId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true
  },
  petId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Pet',
    required: true
  },
  recordDate: {
    type: Date,
    default: Date.now
  },
  meals: [{
    type: {
      type: String,
      enum: ['早餐', '午餐', '晚餐', '加餐'],
      required: true
    },
    food: {
      type: String,
      required: true
    },
    amount: {
      type: String,
      default: ''
    },
    time: {
      type: Date,
      default: Date.now
    },
    notes: {
      type: String,
      default: ''
    }
  }],
  bowelMovements: [{
    type: {
      type: String,
      enum: ['大便', '小便'],
      required: true
    },
    time: {
      type: Date,
      default: Date.now
    },
    quantity: {
      type: String,
      enum: ['少量', '正常', '大量'],
      default: '正常'
    },
    consistency: {
      type: String,
      enum: ['正常', '软便', '腹泻', '便秘'],
      default: '正常'
    },
    notes: {
      type: String,
      default: ''
    }
  }],
  exercises: [{
    type: {
      type: String,
      enum: ['散步', '跑步', '玩耍', '训练', '其他'],
      default: '其他'
    },
    duration: {
      type: Number,
      default: 0
    },
    time: {
      type: Date,
      default: Date.now
    },
    location: {
      type: String,
      default: ''
    },
    notes: {
      type: String,
      default: ''
    }
  }],
  notes: {
    type: String,
    default: ''
  }
}, {
  timestamps: true
});

dailyRecordSchema.index({ petId: 1, recordDate: 1 });

module.exports = mongoose.model('DailyRecord', dailyRecordSchema);