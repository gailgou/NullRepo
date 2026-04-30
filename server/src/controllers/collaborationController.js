const Collaboration = require('../models/Collaboration');
const Ledger = require('../models/Ledger');
const User = require('../models/User');
const { validationResult } = require('express-validator');
const { v4: uuidv4 } = require('uuid');

const getCollaborations = async (req, res, next) => {
  try {
    const ledgerId = req.params.ledgerId;
    const { status } = req.query;

    const query = { ledgerId };
    if (status) {
      query.status = status;
    }

    const collaborations = await Collaboration.find(query)
      .populate('userId', 'username email avatar nickname')
      .populate('inviterId', 'username email avatar')
      .sort({ createdAt: -1 });

    res.json({
      success: true,
      data: {
        collaborations
      }
    });
  } catch (error) {
    next(error);
  }
};

const getUserCollaborations = async (req, res, next) => {
  try {
    const userId = req.session.userId;
    const { status } = req.query;

    const query = { userId };
    if (status) {
      query.status = status;
    }

    const collaborations = await Collaboration.find(query)
      .populate('ledgerId')
      .populate('inviterId', 'username email avatar nickname')
      .sort({ createdAt: -1 });

    const accepted = collaborations.filter(c => c.status === 'accepted');
    const pending = collaborations.filter(c => c.status === 'pending');

    res.json({
      success: true,
      data: {
        collaborations,
        accepted,
        pending,
        byStatus: {
          accepted,
          pending,
          declined: collaborations.filter(c => c.status === 'declined'),
          revoked: collaborations.filter(c => c.status === 'revoked')
        }
      }
    });
  } catch (error) {
    next(error);
  }
};

const createInvitation = async (req, res, next) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({
        success: false,
        message: '输入验证失败',
        errors: errors.array().map(err => ({
          field: err.param,
          message: err.msg
        }))
      });
    }

    const inviterId = req.session.userId;
    const ledgerId = req.params.ledgerId;
    const { email, permission, message } = req.body;

    const ledger = await Ledger.findById(ledgerId);
    if (!ledger) {
      return res.status(404).json({
        success: false,
        message: '账本不存在'
      });
    }

    if (ledger.ownerId.toString() !== inviterId.toString()) {
      return res.status(403).json({
        success: false,
        message: '只有账本创建者可以邀请协作者'
      });
    }

    const targetUser = await User.findOne({ email: email.toLowerCase() });
    
    if (targetUser) {
      if (targetUser._id.toString() === inviterId.toString()) {
        return res.status(400).json({
          success: false,
          message: '不能邀请自己'
        });
      }

      const existingCollaboration = await Collaboration.findOne({
        ledgerId: ledgerId,
        userId: targetUser._id,
        status: { $in: ['pending', 'accepted'] }
      });

      if (existingCollaboration) {
        return res.status(409).json({
          success: false,
          message: existingCollaboration.status === 'pending' 
            ? '已发送过邀请，对方尚未接受' 
            : '该用户已是协作者',
          status: existingCollaboration.status
        });
      }
    }

    const inviteToken = uuidv4();

    const collaboration = new Collaboration({
      ledgerId: ledgerId,
      userId: targetUser ? targetUser._id : null,
      inviterId: inviterId,
      permission: permission || 'read',
      inviteToken: inviteToken,
      inviteEmail: email.toLowerCase(),
      message: message || ''
    });

    await collaboration.save();

    res.status(201).json({
      success: true,
      message: '邀请已发送',
      data: {
        collaboration: {
          ...collaboration.toObject(),
          inviteToken
        }
      }
    });
  } catch (error) {
    next(error);
  }
};

const acceptInvitation = async (req, res, next) => {
  try {
    const userId = req.session.userId;
    const { token } = req.body;

    const collaboration = await Collaboration.findOne({
      inviteToken: token,
      status: 'pending'
    }).populate('ledgerId');

    if (!collaboration) {
      return res.status(404).json({
        success: false,
        message: '邀请链接无效或已过期'
      });
    }

    if (collaboration.ledgerId) {
      if (collaboration.ledgerId.ownerId.toString() === userId.toString()) {
        return res.status(400).json({
          success: false,
          message: '不能接受自己的邀请'
        });
      }
    }

    if (collaboration.userId && collaboration.userId.toString() !== userId.toString()) {
      return res.status(403).json({
        success: false,
        message: '此邀请不属于您'
      });
    }

    const existingCollaboration = await Collaboration.findOne({
      ledgerId: collaboration.ledgerId,
      userId: userId,
      status: { $in: ['pending', 'accepted'] }
    });

    if (existingCollaboration) {
      return res.status(409).json({
        success: false,
        message: existingCollaboration.status === 'pending' 
          ? '您已有待处理的邀请' 
          : '您已经是该账本的协作者',
        status: existingCollaboration.status
      });
    }

    collaboration.userId = userId;
    collaboration.status = 'accepted';
    collaboration.acceptedAt = new Date();
    collaboration.inviteToken = null;

    await collaboration.save();

    const populatedCollaboration = await Collaboration.findById(collaboration._id)
      .populate('ledgerId')
      .populate('inviterId', 'username email avatar nickname');

    res.json({
      success: true,
      message: '已接受邀请',
      data: {
        collaboration: populatedCollaboration
      }
    });
  } catch (error) {
    next(error);
  }
};

const declineInvitation = async (req, res, next) => {
  try {
    const userId = req.session.userId;
    const collaborationId = req.params.collaborationId;

    const collaboration = await Collaboration.findOne({
      _id: collaborationId,
      $or: [
        { userId: userId },
        { inviteEmail: { $exists: true } }
      ],
      status: 'pending'
    });

    if (!collaboration) {
      return res.status(404).json({
        success: false,
        message: '邀请不存在或已处理'
      });
    }

    if (collaboration.userId && collaboration.userId.toString() !== userId.toString()) {
      return res.status(403).json({
        success: false,
        message: '无权处理此邀请'
      });
    }

    collaboration.status = 'declined';
    collaboration.declinedAt = new Date();
    collaboration.inviteToken = null;

    await collaboration.save();

    res.json({
      success: true,
      message: '已拒绝邀请'
    });
  } catch (error) {
    next(error);
  }
};

const revokeCollaboration = async (req, res, next) => {
  try {
    const ownerId = req.session.userId;
    const collaborationId = req.params.collaborationId;

    const collaboration = await Collaboration.findById(collaborationId)
      .populate('ledgerId');

    if (!collaboration) {
      return res.status(404).json({
        success: false,
        message: '协作记录不存在'
      });
    }

    if (!collaboration.ledgerId) {
      return res.status(404).json({
        success: false,
        message: '账本不存在'
      });
    }

    if (collaboration.ledgerId.ownerId.toString() !== ownerId.toString()) {
      return res.status(403).json({
        success: false,
        message: '只有账本创建者可以撤销协作权限'
      });
    }

    if (collaboration.status === 'revoked') {
      return res.status(400).json({
        success: false,
        message: '该协作权限已被撤销'
      });
    }

    collaboration.status = 'revoked';
    collaboration.revokedAt = new Date();
    collaboration.inviteToken = null;

    await collaboration.save();

    res.json({
      success: true,
      message: '已撤销协作权限'
    });
  } catch (error) {
    next(error);
  }
};

const updatePermission = async (req, res, next) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({
        success: false,
        message: '输入验证失败',
        errors: errors.array().map(err => ({
          field: err.param,
          message: err.msg
        }))
      });
    }

    const ownerId = req.session.userId;
    const collaborationId = req.params.collaborationId;
    const { permission } = req.body;

    const collaboration = await Collaboration.findById(collaborationId)
      .populate('ledgerId');

    if (!collaboration) {
      return res.status(404).json({
        success: false,
        message: '协作记录不存在'
      });
    }

    if (!collaboration.ledgerId) {
      return res.status(404).json({
        success: false,
        message: '账本不存在'
      });
    }

    if (collaboration.ledgerId.ownerId.toString() !== ownerId.toString()) {
      return res.status(403).json({
        success: false,
        message: '只有账本创建者可以修改权限'
      });
    }

    if (collaboration.status !== 'accepted') {
      return res.status(400).json({
        success: false,
        message: '只能修改已接受的协作权限'
      });
    }

    collaboration.permission = permission;
    await collaboration.save();

    const populatedCollaboration = await Collaboration.findById(collaboration._id)
      .populate('userId', 'username email avatar nickname');

    res.json({
      success: true,
      message: '权限已更新',
      data: {
        collaboration: populatedCollaboration
      }
    });
  } catch (error) {
    next(error);
  }
};

const getInvitationByToken = async (req, res, next) => {
  try {
    const { token } = req.params;

    const collaboration = await Collaboration.findOne({
      inviteToken: token,
      status: 'pending'
    }).populate('ledgerId')
      .populate('inviterId', 'username email avatar nickname');

    if (!collaboration) {
      return res.status(404).json({
        success: false,
        message: '邀请链接无效或已过期'
      });
    }

    res.json({
      success: true,
      data: {
        invitation: {
          ledger: collaboration.ledgerId,
          inviter: collaboration.inviterId,
          permission: collaboration.permission,
          message: collaboration.message,
          createdAt: collaboration.createdAt
        }
      }
    });
  } catch (error) {
    next(error);
  }
};

module.exports = {
  getCollaborations,
  getUserCollaborations,
  createInvitation,
  acceptInvitation,
  declineInvitation,
  revokeCollaboration,
  updatePermission,
  getInvitationByToken
};
