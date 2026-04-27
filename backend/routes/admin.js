const express = require('express');
const adminController = require('../controllers/adminController');
const { authMiddleware, roleMiddleware } = require('../middleware/auth');

const router = express.Router();

// 获取统计数据
router.get('/dashboard', authMiddleware, roleMiddleware('admin'), adminController.getDashboard);

// 获取用户列表
router.get('/users', authMiddleware, roleMiddleware('admin'), adminController.getUsers);

// 更新用户状态
router.put('/users/:id/status', authMiddleware, roleMiddleware('admin'), adminController.updateUserStatus);

// 获取店铺列表
router.get('/shops', authMiddleware, roleMiddleware('admin'), adminController.getShops);

// 更新店铺状态
router.put('/shops/:id/status', authMiddleware, roleMiddleware('admin'), adminController.updateShopStatus);

// 获取优惠券列表
router.get('/coupons', authMiddleware, roleMiddleware('admin'), adminController.getCoupons);

// 获取评价列表
router.get('/reviews', authMiddleware, roleMiddleware('admin'), adminController.getReviews);

// 删除评价
router.delete('/reviews/:id', authMiddleware, roleMiddleware('admin'), adminController.deleteReview);

module.exports = router;
