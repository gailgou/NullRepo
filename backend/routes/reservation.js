const express = require('express');
const { check, validationResult } = require('express-validator');
const reservationController = require('../controllers/reservationController');
const { authMiddleware, merchantMiddleware } = require('../middleware/auth');

const router = express.Router();

// 用户创建预约
router.post('/', authMiddleware, [
  check('shopId', '店铺ID不能为空').not().isEmpty(),
  check('reservationDate', '预约日期不能为空').not().isEmpty(),
  check('reservationTime', '预约时间不能为空').not().isEmpty(),
  check('contactName', '联系人姓名不能为空').not().isEmpty(),
  check('contactPhone', '联系电话不能为空').not().isEmpty()
], (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() });
  }
  next();
}, reservationController.createReservation);

// 用户获取自己的预约列表
router.get('/my/list', authMiddleware, reservationController.getMyReservations);

// 用户获取单个预约详情
router.get('/:id', authMiddleware, reservationController.getReservationById);

// 用户取消预约
router.put('/:id/cancel', authMiddleware, reservationController.cancelReservation);

// 商户获取自己店铺的预约列表
router.get('/shop/list', authMiddleware, merchantMiddleware, reservationController.getShopReservations);

// 商户确认预约
router.put('/:id/confirm', authMiddleware, merchantMiddleware, reservationController.confirmReservation);

// 商户完成预约
router.put('/:id/complete', authMiddleware, merchantMiddleware, reservationController.completeReservation);

module.exports = router;
