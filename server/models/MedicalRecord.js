const mongoose = require('mongoose');

const medicalRecordSchema = new mongoose.Schema({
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
  visitDate: {
    type: Date,
    required: true
  },
  hospital: {
    type: String,
    default: ''
  },
  doctor: {
    type: String,
    default: ''
  },
  visitType: {
    type: String,
    enum: ['常规检查', '治疗', '手术', '疫苗接种', '急诊', '其他'],
    default: '常规检查'
  },
  symptoms: {
    type: String,
    default: ''
  },
  diagnosis: {
    type: String,
    default: ''
  },
  treatment: {
    type: String,
    default: ''
  },
  medications: [{
    name: {
      type: String,
      required: true
    },
    dosage: {
      type: String,
      default: ''
    },
    frequency: {
      type: String,
      default: ''
    },
    duration: {
      type: String,
      default: ''
    }
  }],
  labResults: [{
    name: {
      type: String,
      required: true
    },
    result: {
      type: String,
      default: ''
    },
    referenceRange: {
      type: String,
      default: ''
    },
    notes: {
      type: String,
      default: ''
    }
  }],
  images: [{
    type: String
  }],
  cost: {
    type: Number,
    default: 0
  },
  nextVisitDate: {
    type: Date,
    default: null
  },
  notes: {
    type: String,
    default: ''
  }
}, {
  timestamps: true
});

medicalRecordSchema.index({ petId: 1, visitDate: -1 });

module.exports = mongoose.model('MedicalRecord', medicalRecordSchema);