const mongoose = require('mongoose');

const activityRegistrationSchema = new mongoose.Schema({
  activity: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Activity',
    required: true
  },
  volunteer: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true
  },
  organization: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Organization',
    required: true
  },
  status: {
    type: String,
    enum: ['pending', 'approved', 'rejected', 'attended', 'completed'],
    default: 'pending'
  },
  appliedAt: {
    type: Date,
    default: Date.now
  },
  approvedBy: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User'
  },
  approvedAt: {
    type: Date
  },
  serviceHours: {
    type: Number,
    default: 0
  },
  hoursApproved: {
    type: Boolean,
    default: false
  },
  hoursApprovedBy: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User'
  },
  hoursApprovedAt: {
    type: Date
  },
  comment: {
    type: String
  },
  skills: [{
    type: String
  }]
}, {
  timestamps: true
});

module.exports = mongoose.model('ActivityRegistration', activityRegistrationSchema);
