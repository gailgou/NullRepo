const pool = require('../config/database');

// 获取用户的浏览记录
const getMyHistory = async (req, res) => {
  try {
    const userId = req.user.id;
    const { page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

    // 获取去重的浏览记录，只显示每个店铺的最新浏览记录
    const [history] = await pool.execute(
      `SELECT DISTINCT 
         bh.shop_id,
         (SELECT MAX(viewed_at) FROM browsing_history WHERE user_id = ? AND shop_id = bh.shop_id) as last_viewed_at,
         s.shop_name, 
         s.shop_logo, 
         s.shop_type, 
         s.address, 
         s.average_rating, 
         s.rating_count, 
         s.business_hours
       FROM browsing_history bh
       JOIN shops s ON bh.shop_id = s.id
       WHERE bh.user_id = ? AND s.status = 'active'
       GROUP BY bh.shop_id, s.id
       ORDER BY last_viewed_at DESC
       LIMIT ? OFFSET ?`,
      [userId, userId, parseInt(limit), parseInt(offset)]
    );

    // 获取总数量
    const [countResult] = await pool.execute(
      `SELECT COUNT(DISTINCT shop_id) as total 
       FROM browsing_history 
       WHERE user_id = ?`,
      [userId]
    );

    res.json({
      success: true,
      data: {
        history,
        total: countResult[0].total,
        page: parseInt(page),
        limit: parseInt(limit)
      }
    });
  } catch (error) {
    console.error('Get my history error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 清空浏览记录
const clearHistory = async (req, res) => {
  try {
    const userId = req.user.id;

    await pool.execute(
      'DELETE FROM browsing_history WHERE user_id = ?',
      [userId]
    );

    res.json({
      success: true,
      message: '浏览记录已清空'
    });
  } catch (error) {
    console.error('Clear history error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

module.exports = {
  getMyHistory,
  clearHistory
};
