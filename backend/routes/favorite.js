const express = require('express');
const favoriteController = require('../controllers/favoriteController');
const { authMiddleware } = require('../middleware/auth');

const router = express.Router();

// 添加收藏
router.post('/', authMiddleware, favoriteController.addFavorite);

// 移除收藏
router.delete('/:shopId', authMiddleware, favoriteController.removeFavorite);

// 获取用户的收藏列表
router.get('/my/list', authMiddleware, favoriteController.getMyFavorites);

// 检查是否已收藏
router.get('/check/:shopId', authMiddleware, favoriteController.checkFavorite);

module.exports = router;
