const express = require('express');
const router = express.Router();
const { param, body } = require('express-validator');
const ledgerController = require('../controllers/ledgerController');
const { isAuthenticated, checkReadPermission, checkWritePermission, checkAdminPermission } = require('../middleware/auth');

const createLedgerValidators = [
  body('name')
    .trim()
    .notEmpty()
    .withMessage('账本名称不能为空')
    .isLength({ max: 100 })
    .withMessage('账本名称最多100个字符'),
  body('description')
    .optional()
    .trim()
    .isLength({ max: 500 })
    .withMessage('描述最多500个字符'),
  body('type')
    .optional()
    .isIn(['personal', 'family', 'business', 'investment', 'other'])
    .withMessage('账本类型无效'),
  body('currency')
    .optional()
    .trim()
    .isLength({ max: 10 })
    .withMessage('货币代码最多10个字符')
];

const updateLedgerValidators = [
  param('ledgerId')
    .isMongoId()
    .withMessage('无效的账本ID'),
  body('name')
    .optional()
    .trim()
    .notEmpty()
    .withMessage('账本名称不能为空')
    .isLength({ max: 100 })
    .withMessage('账本名称最多100个字符'),
  body('description')
    .optional()
    .trim()
    .isLength({ max: 500 })
    .withMessage('描述最多500个字符'),
  body('type')
    .optional()
    .isIn(['personal', 'family', 'business', 'investment', 'other'])
    .withMessage('账本类型无效')
];

const ledgerIdParamValidator = [
  param('ledgerId')
    .isMongoId()
    .withMessage('无效的账本ID')
];

router.get('/', isAuthenticated, ledgerController.getLedgers);

router.post('/', isAuthenticated, createLedgerValidators, ledgerController.createLedger);

router.get('/:ledgerId', isAuthenticated, ledgerIdParamValidator, checkReadPermission, ledgerController.getLedgerById);

router.put('/:ledgerId', isAuthenticated, updateLedgerValidators, checkWritePermission, ledgerController.updateLedger);

router.delete('/:ledgerId', isAuthenticated, ledgerIdParamValidator, checkAdminPermission, ledgerController.deleteLedger);

router.post('/:ledgerId/default', isAuthenticated, ledgerIdParamValidator, ledgerController.setDefaultLedger);

router.get('/:ledgerId/stats', isAuthenticated, ledgerIdParamValidator, checkReadPermission, ledgerController.getLedgerStats);

module.exports = router;
