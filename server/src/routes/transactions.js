const express = require('express');
const router = express.Router({ mergeParams: true });
const { param, body, query } = require('express-validator');
const transactionController = require('../controllers/transactionController');
const { isAuthenticated, checkReadPermission, checkWritePermission } = require('../middleware/auth');

const createTransactionValidators = [
  param('ledgerId')
    .isMongoId()
    .withMessage('无效的账本ID'),
  body('categoryId')
    .notEmpty()
    .withMessage('分类不能为空')
    .isMongoId()
    .withMessage('无效的分类ID'),
  body('amount')
    .notEmpty()
    .withMessage('金额不能为空')
    .isFloat({ min: 0.01 })
    .withMessage('金额必须大于0'),
  body('type')
    .notEmpty()
    .withMessage('必须指定收支类型')
    .isIn(['income', 'expense'])
    .withMessage('类型只能是 income 或 expense'),
  body('transactionDate')
    .optional()
    .isISO8601()
    .withMessage('无效的日期格式'),
  body('description')
    .optional()
    .trim()
    .isLength({ max: 500 })
    .withMessage('描述最多500个字符'),
  body('remark')
    .optional()
    .trim()
    .isLength({ max: 200 })
    .withMessage('备注最多200个字符'),
  body('location')
    .optional()
    .trim()
    .isLength({ max: 200 })
    .withMessage('位置最多200个字符'),
  body('tags')
    .optional()
    .isArray()
    .withMessage('标签必须是数组'),
  body('images')
    .optional()
    .isArray()
    .withMessage('图片必须是数组')
];

const updateTransactionValidators = [
  param('ledgerId')
    .isMongoId()
    .withMessage('无效的账本ID'),
  param('transactionId')
    .isMongoId()
    .withMessage('无效的交易ID'),
  body('categoryId')
    .optional()
    .isMongoId()
    .withMessage('无效的分类ID'),
  body('amount')
    .optional()
    .isFloat({ min: 0.01 })
    .withMessage('金额必须大于0'),
  body('type')
    .optional()
    .isIn(['income', 'expense'])
    .withMessage('类型只能是 income 或 expense'),
  body('transactionDate')
    .optional()
    .isISO8601()
    .withMessage('无效的日期格式')
];

const getTransactionsValidators = [
  param('ledgerId')
    .isMongoId()
    .withMessage('无效的账本ID'),
  query('page')
    .optional()
    .isInt({ min: 1 })
    .withMessage('页码必须大于0'),
  query('limit')
    .optional()
    .isInt({ min: 1, max: 100 })
    .withMessage('每页数量必须在1-100之间'),
  query('type')
    .optional()
    .isIn(['income', 'expense'])
    .withMessage('类型只能是 income 或 expense'),
  query('startDate')
    .optional()
    .isISO8601()
    .withMessage('无效的开始日期格式'),
  query('endDate')
    .optional()
    .isISO8601()
    .withMessage('无效的结束日期格式'),
  query('minAmount')
    .optional()
    .isFloat({ min: 0 })
    .withMessage('最小金额必须大于等于0'),
  query('maxAmount')
    .optional()
    .isFloat({ min: 0 })
    .withMessage('最大金额必须大于等于0')
];

const transactionIdParamValidators = [
  param('ledgerId')
    .isMongoId()
    .withMessage('无效的账本ID'),
  param('transactionId')
    .isMongoId()
    .withMessage('无效的交易ID')
];

const summaryValidators = [
  param('ledgerId')
    .isMongoId()
    .withMessage('无效的账本ID'),
  query('startDate')
    .optional()
    .isISO8601()
    .withMessage('无效的开始日期格式'),
  query('endDate')
    .optional()
    .isISO8601()
    .withMessage('无效的结束日期格式'),
  query('type')
    .optional()
    .isIn(['income', 'expense'])
    .withMessage('类型只能是 income 或 expense')
];

router.get('/', isAuthenticated, checkReadPermission, getTransactionsValidators, transactionController.getTransactions);

router.post('/', isAuthenticated, checkWritePermission, createTransactionValidators, transactionController.createTransaction);

router.get('/daily-summary', isAuthenticated, checkReadPermission, summaryValidators, transactionController.getDailySummary);

router.get('/category-summary', isAuthenticated, checkReadPermission, summaryValidators, transactionController.getCategorySummary);

router.get('/:transactionId', isAuthenticated, checkReadPermission, transactionIdParamValidators, transactionController.getTransactionById);

router.put('/:transactionId', isAuthenticated, checkWritePermission, updateTransactionValidators, transactionController.updateTransaction);

router.delete('/:transactionId', isAuthenticated, checkWritePermission, transactionIdParamValidators, transactionController.deleteTransaction);

module.exports = router;
