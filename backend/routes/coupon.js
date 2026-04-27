const express = require('express');
const { check, validationResult } = require('express-validator');
const couponController = require('../controllers/couponController');
const { authMiddleware, merchantMiddleware } = require('../middleware/auth');

const router = express.Router();

// 获取所有可用优惠券（公开接口）
router.get('/available', couponController.getAvailableCoupons);

// 获取单个优惠券详情（公开接口）
router.get('/:id', couponController.getCouponById);

// 领取优惠券（用户）
router.post('/:id/claim', authMiddleware, couponController.claimCoupon);

// 获取当前用户的优惠券列表
router.get('/my/list', authMiddleware, couponController.getMyCoupons);

// 使用/核销优惠券（用户）
router.post('/my/:id/use', authMiddleware, couponController.useCoupon);

// 商户核销优惠券
router.post('/verify', authMiddleware, merchantMiddleware, [
  check('couponCode', '优惠券码不能为空').not().isEmpty()
], (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() });
  }
  next();
}, couponController.verifyCoupon);

// 商户发布优惠券
router.post('/', authMiddleware, merchantMiddleware, [
  check('couponName', '优惠券名称不能为空').not().isEmpty(),
  check('couponType', '优惠券类型不能为空').not().isEmpty(),
  check('couponType', '优惠券类型只能是 fixed, percentage, free').isIn(['fixed', 'percentage', 'free']),
  check('discountValue', '折扣金额不能为空').not().isEmpty(),
  check('discountValue', '折扣金额必须是正数').isFloat({ min: 0 }),
  check('totalQuantity', '总数量不能为空').not().isEmpty(),
  check('totalQuantity', '总数量必须是正整数').isInt({ min: 1 }),
  check('startDate', '开始日期不能为空').not().isEmpty(),
  check('endDate', '结束日期不能为空').not().isEmpty()
], (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() });
  }
  next();
}, couponController.createCoupon);

// 商户获取自己的优惠券列表
router.get('/my/merchant', authMiddleware, merchantMiddleware, couponController.getMerchantCoupons);

// 商户更新优惠券
router.put('/:id', authMiddleware, merchantMiddleware, [
  check('couponName', '优惠券名称不能为空').optional().not().isEmpty(),
  check('couponType', '优惠券类型只能是 fixed, percentage, free').optional().isIn(['fixed', 'percentage', 'free']),
  check('discountValue', '折扣金额必须是正数').optional().isFloat({ min: 0 }),
  check('totalQuantity', '总数量必须是正整数').optional().isInt({ min: 1 })
], (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() });
  }
  next();
}, couponController.updateCoupon);

// 商户删除优惠券
router.delete('/:id', authMiddleware, merchantMiddleware, couponController.deleteCoupon);

module.exports = router;
