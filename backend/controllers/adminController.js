const pool = require('../config/database');

// 获取统计数据
const getDashboard = async (req, res) => {
  try {
    // 获取用户总数
    const [userCount] = await pool.execute(
      'SELECT COUNT(*) as total FROM users'
    );

    // 获取商户数量
    const [merchantCount] = await pool.execute(
      'SELECT COUNT(*) as total FROM users WHERE role = "merchant"'
    );

    // 获取店铺数量
    const [shopCount] = await pool.execute(
      'SELECT COUNT(*) as total FROM shops WHERE status = "active"'
    );

    // 获取优惠券数量
    const [couponCount] = await pool.execute(
      'SELECT COUNT(*) as total FROM coupons WHERE status = "active"'
    );

    // 获取待审核的商户申请数量
    const [pendingApplicationCount] = await pool.execute(
      'SELECT COUNT(*) as total FROM merchant_applications WHERE status = "pending"'
    );

    // 获取今日预约数量
    const today = new Date().toISOString().split('T')[0];
    const [todayReservationCount] = await pool.execute(
      'SELECT COUNT(*) as total FROM reservations WHERE reservation_date = ?',
      [today]
    );

    res.json({
      success: true,
      data: {
        userCount: userCount[0].total,
        merchantCount: merchantCount[0].total,
        shopCount: shopCount[0].total,
        couponCount: couponCount[0].total,
        pendingApplicationCount: pendingApplicationCount[0].total,
        todayReservationCount: todayReservationCount[0].total
      }
    });
  } catch (error) {
    console.error('Get dashboard error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取用户列表
const getUsers = async (req, res) => {
  try {
    const { role, status, page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

    let query = `
      SELECT id, username, email, phone, avatar, role, status, created_at
      FROM users
    `;
    let countQuery = 'SELECT COUNT(*) as total FROM users';
    let queryParams = [];
    let countParams = [];
    let conditions = [];

    if (role) {
      conditions.push('role = ?');
      queryParams.push(role);
      countParams.push(role);
    }

    if (status) {
      conditions.push('status = ?');
      queryParams.push(status);
      countParams.push(status);
    }

    if (conditions.length > 0) {
      query += ' WHERE ' + conditions.join(' AND ');
      countQuery += ' WHERE ' + conditions.join(' AND ');
    }

    query += ' ORDER BY created_at DESC LIMIT ? OFFSET ?';
    queryParams.push(parseInt(limit), parseInt(offset));

    const [users] = await pool.execute(query, queryParams);
    const [countResult] = await pool.execute(countQuery, countParams);

    res.json({
      success: true,
      data: {
        users,
        total: countResult[0].total,
        page: parseInt(page),
        limit: parseInt(limit)
      }
    });
  } catch (error) {
    console.error('Get users error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 更新用户状态
const updateUserStatus = async (req, res) => {
  try {
    const userId = req.params.id;
    const { status } = req.body;

    if (!status || !['active', 'inactive', 'banned'].includes(status)) {
      return res.status(400).json({
        success: false,
        message: '无效的状态值'
      });
    }

    // 检查用户是否存在
    const [users] = await pool.execute(
      'SELECT id, role FROM users WHERE id = ?',
      [userId]
    );

    if (users.length === 0) {
      return res.status(404).json({
        success: false,
        message: '用户不存在'
      });
    }

    // 不能修改自己的状态
    if (users[0].id === req.user.id) {
      return res.status(400).json({
        success: false,
        message: '不能修改自己的状态'
      });
    }

    // 更新用户状态
    await pool.execute(
      'UPDATE users SET status = ? WHERE id = ?',
      [status, userId]
    );

    res.json({
      success: true,
      message: '用户状态更新成功'
    });
  } catch (error) {
    console.error('Update user status error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取店铺列表
const getShops = async (req, res) => {
  try {
    const { status, shopType, page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

    let query = `
      SELECT s.*, u.username as merchant_name, u.email as merchant_email
      FROM shops s
      JOIN users u ON s.merchant_id = u.id
    `;
    let countQuery = 'SELECT COUNT(*) as total FROM shops';
    let queryParams = [];
    let countParams = [];
    let conditions = [];

    if (status) {
      conditions.push('s.status = ?');
      queryParams.push(status);
      countParams.push(status);
    }

    if (shopType) {
      conditions.push('s.shop_type = ?');
      queryParams.push(shopType);
      countParams.push(shopType);
    }

    if (conditions.length > 0) {
      query += ' WHERE ' + conditions.join(' AND ');
      countQuery += ' WHERE ' + conditions.join(' AND ');
    }

    query += ' ORDER BY s.created_at DESC LIMIT ? OFFSET ?';
    queryParams.push(parseInt(limit), parseInt(offset));

    const [shops] = await pool.execute(query, queryParams);
    const [countResult] = await pool.execute(countQuery, countParams);

    res.json({
      success: true,
      data: {
        shops,
        total: countResult[0].total,
        page: parseInt(page),
        limit: parseInt(limit)
      }
    });
  } catch (error) {
    console.error('Get shops error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 更新店铺状态
const updateShopStatus = async (req, res) => {
  try {
    const shopId = req.params.id;
    const { status } = req.body;

    if (!status || !['active', 'inactive', 'closed'].includes(status)) {
      return res.status(400).json({
        success: false,
        message: '无效的状态值'
      });
    }

    // 检查店铺是否存在
    const [shops] = await pool.execute(
      'SELECT id FROM shops WHERE id = ?',
      [shopId]
    );

    if (shops.length === 0) {
      return res.status(404).json({
        success: false,
        message: '店铺不存在'
      });
    }

    // 更新店铺状态
    await pool.execute(
      'UPDATE shops SET status = ? WHERE id = ?',
      [status, shopId]
    );

    res.json({
      success: true,
      message: '店铺状态更新成功'
    });
  } catch (error) {
    console.error('Update shop status error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取优惠券列表
const getCoupons = async (req, res) => {
  try {
    const { status, shopId, page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

    let query = `
      SELECT c.*, s.shop_name
      FROM coupons c
      JOIN shops s ON c.shop_id = s.id
    `;
    let countQuery = 'SELECT COUNT(*) as total FROM coupons';
    let queryParams = [];
    let countParams = [];
    let conditions = [];

    if (status) {
      conditions.push('c.status = ?');
      queryParams.push(status);
      countParams.push(status);
    }

    if (shopId) {
      conditions.push('c.shop_id = ?');
      queryParams.push(shopId);
      countParams.push(shopId);
    }

    if (conditions.length > 0) {
      query += ' WHERE ' + conditions.join(' AND ');
      countQuery += ' WHERE ' + conditions.join(' AND ');
    }

    query += ' ORDER BY c.created_at DESC LIMIT ? OFFSET ?';
    queryParams.push(parseInt(limit), parseInt(offset));

    const [coupons] = await pool.execute(query, queryParams);
    const [countResult] = await pool.execute(countQuery, countParams);

    res.json({
      success: true,
      data: {
        coupons,
        total: countResult[0].total,
        page: parseInt(page),
        limit: parseInt(limit)
      }
    });
  } catch (error) {
    console.error('Get coupons error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取评价列表
const getReviews = async (req, res) => {
  try {
    const { status, shopId, page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

    let query = `
      SELECT r.*, u.username, u.avatar, s.shop_name
      FROM reviews r
      JOIN users u ON r.user_id = u.id
      JOIN shops s ON r.shop_id = s.id
    `;
    let countQuery = 'SELECT COUNT(*) as total FROM reviews';
    let queryParams = [];
    let countParams = [];
    let conditions = [];

    if (status) {
      conditions.push('r.status = ?');
      queryParams.push(status);
      countParams.push(status);
    }

    if (shopId) {
      conditions.push('r.shop_id = ?');
      queryParams.push(shopId);
      countParams.push(shopId);
    }

    if (conditions.length > 0) {
      query += ' WHERE ' + conditions.join(' AND ');
      countQuery += ' WHERE ' + conditions.join(' AND ');
    }

    query += ' ORDER BY r.created_at DESC LIMIT ? OFFSET ?';
    queryParams.push(parseInt(limit), parseInt(offset));

    const [reviews] = await pool.execute(query, queryParams);
    const [countResult] = await pool.execute(countQuery, countParams);

    res.json({
      success: true,
      data: {
        reviews,
        total: countResult[0].total,
        page: parseInt(page),
        limit: parseInt(limit)
      }
    });
  } catch (error) {
    console.error('Get reviews error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 删除评价
const deleteReview = async (req, res) => {
  try {
    const reviewId = req.params.id;

    // 检查评价是否存在
    const [reviews] = await pool.execute(
      'SELECT id, shop_id, rating FROM reviews WHERE id = ?',
      [reviewId]
    );

    if (reviews.length === 0) {
      return res.status(404).json({
        success: false,
        message: '评价不存在'
      });
    }

    const review = reviews[0];

    // 开始事务
    const connection = await pool.getConnection();
    await connection.beginTransaction();

    try {
      // 软删除评价
      await connection.execute(
        'UPDATE reviews SET status = "deleted" WHERE id = ?',
        [reviewId]
      );

      // 更新店铺的评分和评分数量
      await connection.execute(
        `UPDATE shops 
         SET average_rating = (
           SELECT AVG(rating) FROM reviews WHERE shop_id = ? AND status = 'active'
         ),
         rating_count = (
           SELECT COUNT(*) FROM reviews WHERE shop_id = ? AND status = 'active'
         )
         WHERE id = ?`,
        [review.shop_id, review.shop_id, review.shop_id]
      );

      await connection.commit();

      res.json({
        success: true,
        message: '评价删除成功'
      });
    } catch (error) {
      await connection.rollback();
      throw error;
    } finally {
      connection.release();
    }
  } catch (error) {
    console.error('Delete review error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

module.exports = {
  getDashboard,
  getUsers,
  updateUserStatus,
  getShops,
  updateShopStatus,
  getCoupons,
  getReviews,
  deleteReview
};
