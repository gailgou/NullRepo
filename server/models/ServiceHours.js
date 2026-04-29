const mongoose = require('mongoose');

const serviceHoursSchema = new mongoose.Schema({
  volunteer: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true
  },
  activity: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Activity'
  },
  organization: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Organization',
    required: true
  },
  hours: {
    type: Number,
    required: true
  },
  date: {
    type: Date,
    required: true
  },
  description: {
    type: String
  },
  type: {
    type: String,
    enum: ['activity', 'manual', 'other'],
    default: 'activity'
  },
  status: {
    type: String,
    enum: ['pending', 'approved', 'rejected'],
    default: 'approved'
  },
  approvedBy: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User'
  },
  approvedAt: {
    type: Date
  },
  registration: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'ActivityRegistration'
  }
}, {
  timestamps: true
});

module.exports = mongoose.model('ServiceHours', serviceHoursSchema);
