const express = require('express');
const { check, validationResult } = require('express-validator');
const merchantController = require('../controllers/merchantController');
const { authMiddleware, roleMiddleware } = require('../middleware/auth');

const router = express.Router();

// 提交商户资质申请
router.post('/apply', authMiddleware, [
  check('businessName', '企业名称不能为空').not().isEmpty(),
  check('businessLicense', '营业执照编号不能为空').not().isEmpty(),
  check('legalPerson', '法人姓名不能为空').not().isEmpty(),
  check('idCard', '身份证号不能为空').not().isEmpty(),
  check('idCardFront', '身份证正面照片不能为空').not().isEmpty(),
  check('idCardBack', '身份证背面照片不能为空').not().isEmpty(),
  check('contactPhone', '联系电话不能为空').not().isEmpty(),
  check('businessType', '经营类型不能为空').not().isEmpty()
], (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() });
  }
  next();
}, merchantController.submitApplication);

// 获取当前用户的商户申请状态
router.get('/application', authMiddleware, merchantController.getApplicationStatus);

// 获取所有商户申请（管理员）
router.get('/applications', authMiddleware, roleMiddleware('admin'), merchantController.getAllApplications);

// 审核商户申请（管理员）
router.put('/applications/:id/review', authMiddleware, roleMiddleware('admin'), [
  check('status', '审核状态不能为空').not().isEmpty(),
  check('status', '审核状态只能是 approved 或 rejected').isIn(['approved', 'rejected'])
], (req, res, next) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() });
  }
  next();
}, merchantController.reviewApplication);

module.exports = router;
