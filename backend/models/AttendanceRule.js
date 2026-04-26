const mongoose = require('mongoose');

const attendanceRuleSchema = new mongoose.Schema({
  name: {
    type: String,
    required: true,
    trim: true
  },
  description: {
    type: String,
    default: ''
  },
  workDays: {
    type: [Number],
    required: true,
    default: [1, 2, 3, 4, 5]
  },
  morningShiftStart: {
    type: String,
    required: true,
    default: '09:00'
  },
  morningShiftEnd: {
    type: String,
    required: true,
    default: '12:00'
  },
  afternoonShiftStart: {
    type: String,
    required: true,
    default: '13:30'
  },
  afternoonShiftEnd: {
    type: String,
    required: true,
    default: '18:00'
  },
  lateThreshold: {
    type: Number,
    required: true,
    default: 5
  },
  earlyLeaveThreshold: {
    type: Number,
    required: true,
    default: 5
  },
  absentThreshold: {
    type: Number,
    required: true,
    default: 30
  },
  workHoursPerDay: {
    type: Number,
    required: true,
    default: 7.5
  },
  isActive: {
    type: Boolean,
    default: true
  },
  isDefault: {
    type: Boolean,
    default: false
  },
  createdAt: {
    type: Date,
    default: Date.now
  },
  updatedAt: {
    type: Date,
    default: Date.now
  }
});

attendanceRuleSchema.pre('save', function(next) {
  this.updatedAt = Date.now();
  next();
});

module.exports = mongoose.model('AttendanceRule', attendanceRuleSchema);
