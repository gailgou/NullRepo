const mongoose = require('mongoose');

const attendanceSchema = new mongoose.Schema({
  userId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true
  },
  date: {
    type: Date,
    required: true,
    default: Date.now
  },
  clockIn: {
    type: Date,
    default: null
  },
  clockInLocation: {
    type: {
      latitude: Number,
      longitude: Number,
      address: String
    },
    default: null
  },
  clockInDevice: {
    type: {
      deviceType: String,
      deviceModel: String,
      osVersion: String,
      appVersion: String,
      ipAddress: String
    },
    default: null
  },
  clockOut: {
    type: Date,
    default: null
  },
  clockOutLocation: {
    type: {
      latitude: Number,
      longitude: Number,
      address: String
    },
    default: null
  },
  clockOutDevice: {
    type: {
      deviceType: String,
      deviceModel: String,
      osVersion: String,
      appVersion: String,
      ipAddress: String
    },
    default: null
  },
  status: {
    type: String,
    enum: ['present', 'late', 'early_leave', 'absent', 'half_day'],
    default: 'present'
  },
  workHours: {
    type: Number,
    default: 0
  },
  isMakeUpCard: {
    type: Boolean,
    default: false
  },
  makeUpCardId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'MakeUpCard',
    default: null
  },
  remarks: {
    type: String,
    default: ''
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

attendanceSchema.index({ userId: 1, date: 1 }, { unique: true });

attendanceSchema.pre('save', function(next) {
  this.updatedAt = Date.now();
  next();
});

module.exports = mongoose.model('Attendance', attendanceSchema);
