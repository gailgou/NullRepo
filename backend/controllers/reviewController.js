const pool = require('../config/database');

// 创建评价
const createReview = async (req, res) => {
  try {
    const userId = req.user.id;
    const {
      shopId,
      reservationId,
      rating,
      content,
      images,
      isAnonymous
    } = req.body;

    // 检查店铺是否存在
    const [shops] = await pool.execute(
      'SELECT id, shop_name FROM shops WHERE id = ? AND status = "active"',
      [shopId]
    );

    if (shops.length === 0) {
      return res.status(404).json({
        success: false,
        message: '店铺不存在或已关闭'
      });
    }

    // 检查用户是否已经对该店铺评价过
    const [existingReviews] = await pool.execute(
      'SELECT id FROM reviews WHERE user_id = ? AND shop_id = ?',
      [userId, shopId]
    );

    if (existingReviews.length > 0) {
      return res.status(400).json({
        success: false,
        message: '您已经对该店铺评价过了'
      });
    }

    // 开始事务
    const connection = await pool.getConnection();
    await connection.beginTransaction();

    try {
      // 创建评价
      const [result] = await connection.execute(
        `INSERT INTO reviews 
         (user_id, shop_id, reservation_id, rating, content, images, is_anonymous) 
         VALUES (?, ?, ?, ?, ?, ?, ?)`,
        [
          userId,
          shopId,
          reservationId || null,
          rating,
          content || null,
          images ? JSON.stringify(images) : null,
          isAnonymous || false
        ]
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
        [shopId, shopId, shopId]
      );

      await connection.commit();

      res.status(201).json({
        success: true,
        message: '评价发布成功',
        data: {
          reviewId: result.insertId
        }
      });
    } catch (error) {
      await connection.rollback();
      throw error;
    } finally {
      connection.release();
    }
  } catch (error) {
    console.error('Create review error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取用户的评价列表
const getMyReviews = async (req, res) => {
  try {
    const userId = req.user.id;
    const { page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

    const [reviews] = await pool.execute(
      `SELECT r.*, s.shop_name, s.shop_logo, s.address
       FROM reviews r
       JOIN shops s ON r.shop_id = s.id
       WHERE r.user_id = ? AND r.status = 'active'
       ORDER BY r.created_at DESC
       LIMIT ? OFFSET ?`,
      [userId, parseInt(limit), parseInt(offset)]
    );

    const [countResult] = await pool.execute(
      'SELECT COUNT(*) as total FROM reviews WHERE user_id = ? AND status = "active"',
      [userId]
    );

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
    console.error('Get my reviews error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取单个评价详情
const getReviewById = async (req, res) => {
  try {
    const userId = req.user.id;
    const reviewId = req.params.id;

    const [reviews] = await pool.execute(
      `SELECT r.*, s.shop_name, s.shop_logo, s.address, s.contact_phone
       FROM reviews r
       JOIN shops s ON r.shop_id = s.id
       WHERE r.id = ? AND r.user_id = ? AND r.status = 'active'`,
      [reviewId, userId]
    );

    if (reviews.length === 0) {
      return res.status(404).json({
        success: false,
        message: '评价不存在'
      });
    }

    res.json({
      success: true,
      data: {
        review: reviews[0]
      }
    });
  } catch (error) {
    console.error('Get review by id error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 更新评价
const updateReview = async (req, res) => {
  try {
    const userId = req.user.id;
    const reviewId = req.params.id;
    const { rating, content, images, isAnonymous } = req.body;

    // 检查评价是否存在
    const [reviews] = await pool.execute(
      'SELECT * FROM reviews WHERE id = ? AND user_id = ?',
      [reviewId, userId]
    );

    if (reviews.length === 0) {
      return res.status(404).json({
        success: false,
        message: '评价不存在'
      });
    }

    const review = reviews[0];

    // 检查评价状态
    if (review.status !== 'active') {
      return res.status(400).json({
        success: false,
        message: '评价已被删除或隐藏，无法更新'
      });
    }

    // 构建更新语句
    let updateFields = [];
    let updateValues = [];

    if (rating !== undefined) {
      updateFields.push('rating = ?');
      updateValues.push(rating);
    }

    if (content !== undefined) {
      updateFields.push('content = ?');
      updateValues.push(content);
    }

    if (images !== undefined) {
      updateFields.push('images = ?');
      updateValues.push(images ? JSON.stringify(images) : null);
    }

    if (isAnonymous !== undefined) {
      updateFields.push('is_anonymous = ?');
      updateValues.push(isAnonymous);
    }

    if (updateFields.length === 0) {
      return res.status(400).json({
        success: false,
        message: '没有提供要更新的信息'
      });
    }

    updateValues.push(reviewId);

    // 开始事务
    const connection = await pool.getConnection();
    await connection.beginTransaction();

    try {
      // 更新评价
      await connection.execute(
        `UPDATE reviews SET ${updateFields.join(', ')} WHERE id = ?`,
        updateValues
      );

      // 更新店铺的评分
      await connection.execute(
        `UPDATE shops 
         SET average_rating = (
           SELECT AVG(rating) FROM reviews WHERE shop_id = ? AND status = 'active'
         )
         WHERE id = ?`,
        [review.shop_id, review.shop_id]
      );

      await connection.commit();

      res.json({
        success: true,
        message: '评价更新成功'
      });
    } catch (error) {
      await connection.rollback();
      throw error;
    } finally {
      connection.release();
    }
  } catch (error) {
    console.error('Update review error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 回复评价
const replyReview = async (req, res) => {
  try {
    const shopId = req.shopId;
    const reviewId = req.params.id;
    const { reply } = req.body;

    // 检查评价是否存在且属于当前店铺
    const [reviews] = await pool.execute(
      'SELECT * FROM reviews WHERE id = ? AND shop_id = ?',
      [reviewId, shopId]
    );

    if (reviews.length === 0) {
      return res.status(404).json({
        success: false,
        message: '评价不存在或不属于此店铺'
      });
    }

    const review = reviews[0];

    // 检查评价状态
    if (review.status !== 'active') {
      return res.status(400).json({
        success: false,
        message: '评价已被删除或隐藏，无法回复'
      });
    }

    // 更新评价的回复
    await pool.execute(
      'UPDATE reviews SET reply = ?, reply_at = NOW() WHERE id = ?',
      [reply, reviewId]
    );

    res.json({
      success: true,
      message: '回复成功'
    });
  } catch (error) {
    console.error('Reply review error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取店铺的评价列表
const getShopReviews = async (req, res) => {
  try {
    const shopId = req.shopId;
    const { rating, page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

    let query = `
      SELECT r.*, u.username, u.avatar
      FROM reviews r
      LEFT JOIN users u ON r.user_id = u.id
      WHERE r.shop_id = ? AND r.status = 'active'
    `;
    let countQuery = `
      SELECT COUNT(*) as total 
      FROM reviews 
      WHERE shop_id = ? AND status = 'active'
    `;
    let queryParams = [shopId];
    let countParams = [shopId];

    if (rating) {
      query += ' AND r.rating = ?';
      countQuery += ' AND rating = ?';
      queryParams.push(parseInt(rating));
      countParams.push(parseInt(rating));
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
    console.error('Get shop reviews error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

module.exports = {
  createReview,
  getMyReviews,
  getReviewById,
  updateReview,
  replyReview,
  getShopReviews
};
