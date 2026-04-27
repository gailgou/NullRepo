const express = require('express');
const { check, validationResult } = require('express-validator');
const shopController = require('../controllers/shopController');
const { authMiddleware, merchantMiddleware } = require('../middleware/auth');

const router = express.Router();

// 获取所有店铺（公开接口）
router.get('/', shopController.getAllShops);

// 获取单个店铺详情（公开接口）
router.get('/:id', shopController.getShopById);

// 搜索店铺（公开接口）
router.get('/search', shopController.searchShops);

// 创建店铺（商户）
router.post('/', authMiddleware, [
  check('shopName', '店铺名称不能为空').not().isEmpty(),
  check('shopType', '店铺类型不能为空').not().isEmpty(),
  check('address', '店铺地址不能为空').not().isEmpty()
], (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() });
  }
  next();
}, shopController.createShop);

// 获取当前商户的店铺信息
router.get('/my/shop', authMiddleware, merchantMiddleware, shopController.getMyShop);

// 更新店铺信息（商户）
router.put('/my/shop', authMiddleware, merchantMiddleware, [
  check('shopName', '店铺名称不能为空').optional().not().isEmpty(),
  check('shopType', '店铺类型不能为空').optional().not().isEmpty(),
  check('address', '店铺地址不能为空').optional().not().isEmpty()
], (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() });
  }
  next();
}, shopController.updateShop);

// 获取店铺的评价列表（公开接口）
router.get('/:id/reviews', shopController.getShopReviews);

// 获取店铺的优惠券列表（公开接口）
router.get('/:id/coupons', shopController.getShopCoupons);

module.exports = router;
