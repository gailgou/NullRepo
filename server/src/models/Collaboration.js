const mongoose = require('mongoose');

const collaborationSchema = new mongoose.Schema({
  ledgerId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Ledger',
    required: [true, '协作必须关联某个账本']
  },
  userId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: [true, '必须指定协作用户']
  },
  inviterId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: [true, '必须指定邀请人']
  },
  permission: {
    type: String,
    required: [true, '必须指定权限类型'],
    enum: ['read', 'write', 'admin'],
    default: 'read'
  },
  status: {
    type: String,
    enum: ['pending', 'accepted', 'declined', 'revoked'],
    default: 'pending'
  },
  inviteToken: {
    type: String,
    unique: true,
    sparse: true
  },
  inviteEmail: {
    type: String,
    lowercase: true,
    trim: true
  },
  message: {
    type: String,
    trim: true,
    maxlength: [200, '邀请消息最多200个字符'],
    default: ''
  },
  acceptedAt: {
    type: Date,
    default: null
  },
  declinedAt: {
    type: Date,
    default: null
  },
  revokedAt: {
    type: Date,
    default: null
  },
  lastAccessAt: {
    type: Date,
    default: null
  }
}, {
  timestamps: true,
  toJSON: { virtuals: true },
  toObject: { virtuals: true }
});

collaborationSchema.index({ ledgerId: 1, userId: 1 }, { unique: true, partialFilterExpression: { status: { $in: ['pending', 'accepted'] } } });
collaborationSchema.index({ ledgerId: 1, status: 1 });
collaborationSchema.index({ userId: 1, status: 1 });
collaborationSchema.index({ inviteToken: 1 });
collaborationSchema.index({ inviteEmail: 1, status: 1 });

collaborationSchema.statics.hasWritePermission = async function(userId, ledgerId) {
  const collaboration = await this.findOne({
    ledgerId: ledgerId,
    userId: userId,
    status: 'accepted',
    permission: { $in: ['write', 'admin'] }
  });
  
  return !!collaboration;
};

collaborationSchema.statics.hasReadPermission = async function(userId, ledgerId) {
  const collaboration = await this.findOne({
    ledgerId: ledgerId,
    userId: userId,
    status: 'accepted',
    permission: { $in: ['read', 'write', 'admin'] }
  });
  
  return !!collaboration;
};

collaborationSchema.statics.hasAdminPermission = async function(userId, ledgerId) {
  const collaboration = await this.findOne({
    ledgerId: ledgerId,
    userId: userId,
    status: 'accepted',
    permission: 'admin'
  });
  
  return !!collaboration;
};

collaborationSchema.statics.getLedgerCollaborators = async function(ledgerId) {
  return this.find({
    ledgerId: ledgerId,
    status: 'accepted'
  })
  .populate('userId', 'username email avatar nickname')
  .populate('inviterId', 'username email avatar');
};

collaborationSchema.statics.getUserLedgers = async function(userId) {
  return this.find({
    userId: userId,
    status: 'accepted'
  })
  .populate('ledgerId')
  .populate('inviterId', 'username email avatar');
};

module.exports = mongoose.model('Collaboration', collaborationSchema);
