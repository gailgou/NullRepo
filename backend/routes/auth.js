const express = require('express');
const { check, validationResult } = require('express-validator');
const authController = require('../controllers/authController');
const { authMiddleware } = require('../middleware/auth');

const router = express.Router();

// 用户注册
router.post('/register', [
  check('username', '用户名不能为空').not().isEmpty(),
  check('username', '用户名长度必须在3-50个字符之间').isLength({ min: 3, max: 50 }),
  check('email', '邮箱格式不正确').isEmail(),
  check('password', '密码不能为空').not().isEmpty(),
  check('password', '密码长度必须在6-100个字符之间').isLength({ min: 6, max: 100 })
], (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    const firstError = errors.array()[0];
    return res.status(400).json({ 
      success: false, 
      message: firstError.msg,
      errors: errors.array() 
    });
  }
  next();
}, authController.register);

// 用户登录
router.post('/login', [
  check('email', '邮箱格式不正确').isEmail(),
  check('password', '密码不能为空').not().isEmpty()
], (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    const firstError = errors.array()[0];
    return res.status(400).json({ 
      success: false, 
      message: firstError.msg,
      errors: errors.array() 
    });
  }
  next();
}, authController.login);

// 获取当前用户信息
router.get('/me', authMiddleware, authController.getCurrentUser);

// 更新用户信息
router.put('/profile', authMiddleware, [
  check('username', '用户名长度必须在3-50个字符之间').optional().isLength({ min: 3, max: 50 }),
  check('phone', '手机号格式不正确').optional().matches(/^1[3-9]\d{9}$/)
], (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() });
  }
  next();
}, authController.updateProfile);

// 修改密码
router.put('/password', authMiddleware, [
  check('oldPassword', '旧密码不能为空').not().isEmpty(),
  check('newPassword', '新密码不能为空').not().isEmpty(),
  check('newPassword', '新密码长度必须在6-100个字符之间').isLength({ min: 6, max: 100 })
], (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() });
  }
  next();
}, authController.changePassword);

module.exports = router;
