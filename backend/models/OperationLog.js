const mongoose = require('mongoose');

const operationLogSchema = new mongoose.Schema({
  user: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true
  },
  role: {
    type: String,
    required: true,
    enum: ['student', 'teacher']
  },
  action: {
    type: String,
    required: true
  },
  category: {
    type: String,
    required: true,
    enum: ['login', 'class', 'student', 'attendance', 'leave', 'approval', 'system']
  },
  details: {
    type: mongoose.Schema.Types.Mixed
  },
  ip: {
    type: String
  },
  userAgent: {
    type: String
  },
  createdAt: {
    type: Date,
    default: Date.now
  }
});

module.exports = mongoose.model('OperationLog', operationLogSchema);
