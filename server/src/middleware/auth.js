const isAuthenticated = (req, res, next) => {
  if (req.session && req.session.userId) {
    return next();
  }
  
  return res.status(401).json({
    success: false,
    message: '请先登录'
  });
};

const optionalAuth = (req, res, next) => {
  if (req.session && req.session.userId) {
    return next();
  }
  req.session = null;
  return next();
};

const checkLedgerPermission = (permission) => {
  return async (req, res, next) => {
    try {
      const { ledgerId } = req.params;
      const userId = req.session.userId;
      
      const Ledger = require('../models/Ledger');
      const Collaboration = require('../models/Collaboration');
      
      const ledger = await Ledger.findById(ledgerId);
      
      if (!ledger) {
        return res.status(404).json({
          success: false,
          message: '账本不存在'
        });
      }
      
      if (ledger.ownerId.toString() === userId.toString()) {
        req.ledger = ledger;
        req.userPermission = 'owner';
        return next();
      }
      
      const collaboration = await Collaboration.findOne({
        ledgerId: ledgerId,
        userId: userId,
        status: 'accepted'
      });
      
      if (!collaboration) {
        return res.status(403).json({
          success: false,
          message: '您没有权限访问此账本'
        });
      }
      
      const permissionLevels = {
        'read': 1,
        'write': 2,
        'admin': 3,
        'owner': 4
      };
      
      const userLevel = permissionLevels[collaboration.permission] || 0;
      const requiredLevel = permissionLevels[permission] || 0;
      
      if (userLevel < requiredLevel) {
        return res.status(403).json({
          success: false,
          message: '权限不足'
        });
      }
      
      req.ledger = ledger;
      req.userPermission = collaboration.permission;
      return next();
      
    } catch (error) {
      console.error('权限检查错误:', error);
      return res.status(500).json({
        success: false,
        message: '服务器错误'
      });
    }
  };
};

const checkWritePermission = checkLedgerPermission('write');
const checkReadPermission = checkLedgerPermission('read');
const checkAdminPermission = checkLedgerPermission('admin');

module.exports = {
  isAuthenticated,
  optionalAuth,
  checkLedgerPermission,
  checkReadPermission,
  checkWritePermission,
  checkAdminPermission
};
