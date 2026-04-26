const express = require('express');
const { body } = require('express-validator');
const { authenticateToken, authorizeRoles } = require('../middleware/auth');
const userController = require('../controllers/userController');

const router = express.Router();

router.post(
  '/register',
  [
    body('username').notEmpty().withMessage('用户名不能为空'),
    body('password').isLength({ min: 6 }).withMessage('密码至少6个字符'),
    body('name').notEmpty().withMessage('姓名不能为空'),
    body('email').isEmail().withMessage('邮箱格式不正确')
  ],
  userController.register
);

router.post(
  '/login',
  [
    body('username').notEmpty().withMessage('用户名不能为空'),
    body('password').notEmpty().withMessage('密码不能为空')
  ],
  userController.login
);

router.get(
  '/profile',
  authenticateToken,
  userController.getProfile
);

router.put(
  '/profile',
  authenticateToken,
  userController.updateProfile
);

router.put(
  '/password',
  authenticateToken,
  userController.changePassword
);

router.get(
  '/',
  authenticateToken,
  authorizeRoles('admin'),
  userController.getAllUsers
);

router.put(
  '/:id/status',
  authenticateToken,
  authorizeRoles('admin'),
  userController.updateUserStatus
);

module.exports = router;
