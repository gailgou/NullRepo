const jwt = require('jsonwebtoken');
const pool = require('../config/database');

const authMiddleware = async (req, res, next) => {
  try {
    const token = req.header('Authorization')?.replace('Bearer ', '');
    
    if (!token) {
      return res.status(401).json({ 
        success: false, 
        message: '访问被拒绝，未提供令牌' 
      });
    }

    const decoded = jwt.verify(token, process.env.JWT_SECRET);
    
    // 检查用户是否存在
    const [users] = await pool.execute(
      'SELECT id, username, email, role, status FROM users WHERE id = ?',
      [decoded.id]
    );

    if (users.length === 0) {
      return res.status(401).json({ 
        success: false, 
        message: '无效的令牌，用户不存在' 
      });
    }

    const user = users[0];
    
    if (user.status !== 'active') {
      return res.status(403).json({ 
        success: false, 
        message: '账户已被禁用，请联系管理员' 
      });
    }

    req.user = user;
    next();
  } catch (error) {
    console.error('Auth middleware error:', error);
    
    if (error.name === 'JsonWebTokenError') {
      return res.status(401).json({ 
        success: false, 
        message: '无效的令牌' 
      });
    }
    
    if (error.name === 'TokenExpiredError') {
      return res.status(401).json({ 
        success: false, 
        message: '令牌已过期' 
      });
    }

    res.status(500).json({ 
      success: false, 
      message: '服务器内部错误' 
    });
  }
};

const roleMiddleware = (...roles) => {
  return (req, res, next) => {
    if (!req.user || !roles.includes(req.user.role)) {
      return res.status(403).json({ 
        success: false, 
        message: '权限不足，无法访问此资源' 
      });
    }
    next();
  };
};

const merchantMiddleware = async (req, res, next) => {
  try {
    const user = req.user;
    
    // 检查用户是否是商户
    if (user.role !== 'merchant') {
      return res.status(403).json({ 
        success: false, 
        message: '只有商户可以访问此资源' 
      });
    }

    // 检查商户是否有店铺
    const [shops] = await pool.execute(
      'SELECT id FROM shops WHERE merchant_id = ?',
      [user.id]
    );

    if (shops.length === 0) {
      return res.status(403).json({ 
        success: false, 
        message: '您还没有创建店铺，请先创建店铺' 
      });
    }

    req.shopId = shops[0].id;
    next();
  } catch (error) {
    console.error('Merchant middleware error:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器内部错误' 
    });
  }
};

module.exports = {
  authMiddleware,
  roleMiddleware,
  merchantMiddleware
};
