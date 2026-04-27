const express = require('express');
const { check, validationResult } = require('express-validator');
const reviewController = require('../controllers/reviewController');
const { authMiddleware, merchantMiddleware } = require('../middleware/auth');

const router = express.Router();

// 用户发布评价
router.post('/', authMiddleware, [
  check('shopId', '店铺ID不能为空').not().isEmpty(),
  check('rating', '评分不能为空').not().isEmpty(),
  check('rating', '评分必须在1-5之间').isInt({ min: 1, max: 5 })
], (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() });
  }
  next();
}, reviewController.createReview);

// 用户获取自己的评价列表
router.get('/my/list', authMiddleware, reviewController.getMyReviews);

// 用户获取单个评价详情
router.get('/:id', authMiddleware, reviewController.getReviewById);

// 用户更新评价
router.put('/:id', authMiddleware, [
  check('rating', '评分必须在1-5之间').optional().isInt({ min: 1, max: 5 })
], (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() });
  }
  next();
}, reviewController.updateReview);

// 商户回复评价
router.put('/:id/reply', authMiddleware, merchantMiddleware, [
  check('reply', '回复内容不能为空').not().isEmpty()
], (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() });
  }
  next();
}, reviewController.replyReview);

// 商户获取自己店铺的评价列表
router.get('/shop/list', authMiddleware, merchantMiddleware, reviewController.getShopReviews);

module.exports = router;
