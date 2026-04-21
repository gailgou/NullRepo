const OperationLog = require('../models/OperationLog');

const logOperation = (category, action, details) => {
  return async (req, res, next) => {
    try {
      const originalJson = res.json;
      
      res.json = async function(data) {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          const log = new OperationLog({
            user: req.user._id,
            role: req.user.role,
            action: action,
            category: category,
            details: details || { ...req.body, ...req.params, ...req.query },
            ip: req.ip || req.connection.remoteAddress,
            userAgent: req.headers['user-agent']
          });
          await log.save();
        }
        return originalJson.call(this, data);
      };
      
      next();
    } catch (error) {
      console.error('日志记录失败:', error);
      next();
    }
  };
};

const logLogin = async (user, req, success, errorMessage = '') => {
  try {
    const log = new OperationLog({
      user: user._id,
      role: user.role,
      action: success ? '登录成功' : '登录失败',
      category: 'login',
      details: success ? { message: '用户成功登录' } : { error: errorMessage },
      ip: req.ip || req.connection.remoteAddress,
      userAgent: req.headers['user-agent']
    });
    await log.save();
  } catch (error) {
    console.error('登录日志记录失败:', error);
  }
};

module.exports = { logOperation, logLogin };
