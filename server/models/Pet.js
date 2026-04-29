const mongoose = require('mongoose');

const petSchema = new mongoose.Schema({
  userId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true
  },
  name: {
    type: String,
    required: true,
    trim: true
  },
  species: {
    type: String,
    required: true,
    enum: ['狗', '猫', '鸟', '兔子', '仓鼠', '其他']
  },
  breed: {
    type: String,
    default: ''
  },
  gender: {
    type: String,
    enum: ['公', '母', '未知'],
    default: '未知'
  },
  birthDate: {
    type: Date,
    default: null
  },
  weight: {
    type: Number,
    default: null
  },
  avatar: {
    type: String,
    default: ''
  },
  description: {
    type: String,
    default: ''
  },
  isNeutered: {
    type: Boolean,
    default: false
  }
}, {
  timestamps: true
});

module.exports = mongoose.model('Pet', petSchema);