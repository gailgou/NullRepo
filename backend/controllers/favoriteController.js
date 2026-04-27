const pool = require('../config/database');

// 添加收藏
const addFavorite = async (req, res) => {
  try {
    const userId = req.user.id;
    const { shopId } = req.body;

    if (!shopId) {
      return res.status(400).json({
        success: false,
        message: '店铺ID不能为空'
      });
    }

    // 检查店铺是否存在
    const [shops] = await pool.execute(
      'SELECT id FROM shops WHERE id = ? AND status = "active"',
      [shopId]
    );

    if (shops.length === 0) {
      return res.status(404).json({
        success: false,
        message: '店铺不存在或已关闭'
      });
    }

    // 检查是否已经收藏
    const [existingFavorites] = await pool.execute(
      'SELECT id FROM favorites WHERE user_id = ? AND shop_id = ?',
      [userId, shopId]
    );

    if (existingFavorites.length > 0) {
      return res.status(400).json({
        success: false,
        message: '已经收藏过该店铺'
      });
    }

    // 添加收藏
    await pool.execute(
      'INSERT INTO favorites (user_id, shop_id) VALUES (?, ?)',
      [userId, shopId]
    );

    res.json({
      success: true,
      message: '收藏成功'
    });
  } catch (error) {
    console.error('Add favorite error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 移除收藏
const removeFavorite = async (req, res) => {
  try {
    const userId = req.user.id;
    const shopId = req.params.shopId;

    // 检查是否已收藏
    const [existingFavorites] = await pool.execute(
      'SELECT id FROM favorites WHERE user_id = ? AND shop_id = ?',
      [userId, shopId]
    );

    if (existingFavorites.length === 0) {
      return res.status(404).json({
        success: false,
        message: '未收藏该店铺'
      });
    }

    // 移除收藏
    await pool.execute(
      'DELETE FROM favorites WHERE user_id = ? AND shop_id = ?',
      [userId, shopId]
    );

    res.json({
      success: true,
      message: '取消收藏成功'
    });
  } catch (error) {
    console.error('Remove favorite error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取用户的收藏列表
const getMyFavorites = async (req, res) => {
  try {
    const userId = req.user.id;
    const { page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

    const [favorites] = await pool.execute(
      `SELECT f.*, s.shop_name, s.shop_logo, s.shop_type, s.address, 
              s.average_rating, s.rating_count, s.business_hours
       FROM favorites f
       JOIN shops s ON f.shop_id = s.id
       WHERE f.user_id = ? AND s.status = 'active'
       ORDER BY f.created_at DESC
       LIMIT ? OFFSET ?`,
      [userId, parseInt(limit), parseInt(offset)]
    );

    const [countResult] = await pool.execute(
      `SELECT COUNT(*) as total 
       FROM favorites f
       JOIN shops s ON f.shop_id = s.id
       WHERE f.user_id = ? AND s.status = 'active'`,
      [userId]
    );

    res.json({
      success: true,
      data: {
        favorites,
        total: countResult[0].total,
        page: parseInt(page),
        limit: parseInt(limit)
      }
    });
  } catch (error) {
    console.error('Get my favorites error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 检查是否已收藏
const checkFavorite = async (req, res) => {
  try {
    const userId = req.user.id;
    const shopId = req.params.shopId;

    const [favorites] = await pool.execute(
      'SELECT id FROM favorites WHERE user_id = ? AND shop_id = ?',
      [userId, shopId]
    );

    res.json({
      success: true,
      data: {
        isFavorited: favorites.length > 0
      }
    });
  } catch (error) {
    console.error('Check favorite error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

module.exports = {
  addFavorite,
  removeFavorite,
  getMyFavorites,
  checkFavorite
};
