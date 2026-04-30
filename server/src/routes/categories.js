const express = require('express');
const router = express.Router({ mergeParams: true });
const { param, body } = require('express-validator');
const categoryController = require('../controllers/categoryController');
const { isAuthenticated, checkReadPermission, checkWritePermission } = require('../middleware/auth');

const createCategoryValidators = [
  param('ledgerId')
    .isMongoId()
    .withMessage('无效的账本ID'),
  body('name')
    .trim()
    .notEmpty()
    .withMessage('分类名称不能为空')
    .isLength({ max: 50 })
    .withMessage('分类名称最多50个字符'),
  body('type')
    .notEmpty()
    .withMessage('必须指定收支类型')
    .isIn(['income', 'expense'])
    .withMessage('类型只能是 income 或 expense'),
  body('sortOrder')
    .optional()
    .isInt({ min: 0 })
    .withMessage('排序必须是正整数'),
  body('parentId')
    .optional()
    .isMongoId()
    .withMessage('无效的父分类ID')
];

const updateCategoryValidators = [
  param('ledgerId')
    .isMongoId()
    .withMessage('无效的账本ID'),
  param('categoryId')
    .isMongoId()
    .withMessage('无效的分类ID'),
  body('name')
    .optional()
    .trim()
    .notEmpty()
    .withMessage('分类名称不能为空')
    .isLength({ max: 50 })
    .withMessage('分类名称最多50个字符'),
  body('sortOrder')
    .optional()
    .isInt({ min: 0 })
    .withMessage('排序必须是正整数'),
  body('isEnabled')
    .optional()
    .isBoolean()
    .withMessage('isEnabled 必须是布尔值')
];

const batchUpdateValidators = [
  param('ledgerId')
    .isMongoId()
    .withMessage('无效的账本ID'),
  body('categories')
    .isArray({ min: 1 })
    .withMessage('categories 必须是非空数组'),
  body('categories.*.id')
    .isMongoId()
    .withMessage('无效的分类ID'),
  body('categories.*.sortOrder')
    .isInt({ min: 0 })
    .withMessage('排序必须是正整数')
];

const idParamValidators = [
  param('ledgerId')
    .isMongoId()
    .withMessage('无效的账本ID'),
  param('categoryId')
    .isMongoId()
    .withMessage('无效的分类ID')
];

router.get('/', isAuthenticated, checkReadPermission, categoryController.getCategories);

router.post('/', isAuthenticated, checkWritePermission, createCategoryValidators, categoryController.createCategory);

router.get('/:categoryId', isAuthenticated, checkReadPermission, idParamValidators, categoryController.getCategoryById);

router.put('/:categoryId', isAuthenticated, checkWritePermission, updateCategoryValidators, categoryController.updateCategory);

router.delete('/:categoryId', isAuthenticated, checkWritePermission, idParamValidators, categoryController.deleteCategory);

router.post('/batch-sort', isAuthenticated, checkWritePermission, batchUpdateValidators, categoryController.batchUpdateSortOrder);

module.exports = router;
