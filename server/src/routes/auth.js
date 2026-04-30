const express = require('express');
const router = express.Router();
const { body } = require('express-validator');
const authController = require('../controllers/authController');
const { isAuthenticated, optionalAuth } = require('../middleware/auth');
const { checkLoginLimit } = require('../middleware/loginLimiter');

const registerValidators = [
  body('username')
    .trim()
    .isLength({ min: 3, max: 20 })
    .withMessage('用户名必须在3-20个字符之间')
    .matches(/^[a-zA-Z0-9_\u4e00-\u9fa5]+$/)
    .withMessage('用户名只能包含字母、数字、下划线和中文'),
  body('email')
    .isEmail()
    .withMessage('请输入有效的邮箱地址')
    .normalizeEmail(),
  body('password')
    .isLength({ min: 6 })
    .withMessage('密码至少6个字符')
    .matches(/^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d@$!%*#?&]{6,}$/)
    .withMessage('密码必须包含字母和数字，可包含特殊字符')
];

const loginValidators = [
  body('username')
    .trim()
    .notEmpty()
    .withMessage('用户名或邮箱不能为空'),
  body('password')
    .notEmpty()
    .withMessage('密码不能为空')
];

const updateProfileValidators = [
  body('nickname')
    .optional()
    .trim()
    .isLength({ max: 50 })
    .withMessage('昵称最多50个字符'),
  body('avatar')
    .optional()
    .trim()
];

const changePasswordValidators = [
  body('oldPassword')
    .notEmpty()
    .withMessage('原密码不能为空'),
  body('newPassword')
    .isLength({ min: 6 })
    .withMessage('新密码至少6个字符')
    .matches(/^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d@$!%*#?&]{6,}$/)
    .withMessage('新密码必须包含字母和数字，可包含特殊字符')
];

router.post('/register', registerValidators, authController.register);

router.post('/login', checkLoginLimit, loginValidators, authController.login);

router.post('/logout', isAuthenticated, authController.logout);

router.get('/me', isAuthenticated, authController.getCurrentUser);

router.put('/profile', isAuthenticated, updateProfileValidators, authController.updateProfile);

router.put('/password', isAuthenticated, changePasswordValidators, authController.changePassword);

router.get('/check', optionalAuth, (req, res) => {
  if (req.session && req.session.userId) {
    res.json({
      success: true,
      data: {
        isAuthenticated: true,
        userId: req.session.userId
      }
    });
  } else {
    res.json({
      success: true,
      data: {
        isAuthenticated: false
      }
    });
  }
});

module.exports = router;
