const mongoose = require('mongoose');

const needSchema = new mongoose.Schema({
  title: {
    type: String,
    required: true,
    trim: true
  },
  description: {
    type: String,
    required: true
  },
  category: {
    type: String,
    required: true
  },
  publisher: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true
  },
  contactPerson: {
    type: String,
    required: true
  },
  contactPhone: {
    type: String,
    required: true
  },
  location: {
    type: String
  },
  urgency: {
    type: String,
    enum: ['low', 'medium', 'high', 'urgent'],
    default: 'medium'
  },
  deadline: {
    type: Date
  },
  status: {
    type: String,
    enum: ['pending', 'published', 'matched', 'processing', 'completed', 'cancelled'],
    default: 'published'
  },
  matchedOrganization: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Organization'
  },
  matchedActivity: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Activity'
  },
  matchedBy: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User'
  },
  matchedAt: {
    type: Date
  },
  isPublic: {
    type: Boolean,
    default: true
  },
  images: [{
    type: String
  }],
  adminNotes: {
    type: String
  },
  solution: {
    type: String
  },
  completedAt: {
    type: Date
  }
}, {
  timestamps: true
});

module.exports = mongoose.model('Need', needSchema);
