const mongoose = require('mongoose');

const makeUpCardSchema = new mongoose.Schema({
  userId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true
  },
  date: {
    type: Date,
    required: true
  },
  type: {
    type: String,
    enum: ['clock_in', 'clock_out', 'both'],
    required: true
  },
  reason: {
    type: String,
    required: true,
    trim: true
  },
  evidence: {
    type: [String],
    default: []
  },
  proposedClockInTime: {
    type: Date,
    default: null
  },
  proposedClockOutTime: {
    type: Date,
    default: null
  },
  status: {
    type: String,
    enum: ['pending', 'approved', 'rejected'],
    default: 'pending'
  },
  approverId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    default: null
  },
  approvalComment: {
    type: String,
    default: ''
  },
  approvalTime: {
    type: Date,
    default: null
  },
  attendanceRecordId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Attendance',
    default: null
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

makeUpCardSchema.index({ userId: 1, date: 1, type: 1 }, { unique: true });

makeUpCardSchema.pre('save', function(next) {
  this.updatedAt = Date.now();
  next();
});

module.exports = mongoose.model('MakeUpCard', makeUpCardSchema);
