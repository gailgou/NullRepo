const mongoose = require('mongoose');

const reminderSchema = new mongoose.Schema({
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
  type: {
    type: String,
    enum: ['疫苗', '驱虫', '体检', '其他'],
    required: true
  },
  title: {
    type: String,
    required: true
  },
  description: {
    type: String,
    default: ''
  },
  reminderDate: {
    type: Date,
    required: true
  },
  reminderTime: {
    type: String,
    default: '09:00'
  },
  isRepeating: {
    type: Boolean,
    default: false
  },
  repeatInterval: {
    type: String,
    enum: ['天', '周', '月', '年'],
    default: '月'
  },
  repeatFrequency: {
    type: Number,
    default: 1
  },
  isCompleted: {
    type: Boolean,
    default: false
  },
  completedDate: {
    type: Date,
    default: null
  }
}, {
  timestamps: true
});

reminderSchema.index({ userId: 1, reminderDate: 1 });
reminderSchema.index({ petId: 1 });

module.exports = mongoose.model('Reminder', reminderSchema);