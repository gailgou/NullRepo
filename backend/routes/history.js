const express = require('express');
const historyController = require('../controllers/historyController');
const { authMiddleware } = require('../middleware/auth');

const router = express.Router();

// 获取用户的浏览记录
router.get('/my/list', authMiddleware, historyController.getMyHistory);

// 清空浏览记录
router.delete('/clear', authMiddleware, historyController.clearHistory);

module.exports = router;
