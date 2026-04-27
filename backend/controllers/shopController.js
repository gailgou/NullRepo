const pool = require('../config/database');

// 获取所有店铺
const getAllShops = async (req, res) => {
  try {
    const { shopType, page = 1, limit = 10, sortBy = 'rating' } = req.query;
    const offset = (page - 1) * limit;

    let query = `
      SELECT id, shop_name, shop_logo, shop_type, business_hours, address, 
             latitude, longitude, contact_phone, description, average_rating, 
             rating_count, status, created_at
      FROM shops 
      WHERE status = 'active'
    `;
    let countQuery = 'SELECT COUNT(*) as total FROM shops WHERE status = "active"';
    let queryParams = [];
    let countParams = [];

    if (shopType) {
      query += ' AND shop_type = ?';
      countQuery += ' AND shop_type = ?';
      queryParams.push(shopType);
      countParams.push(shopType);
    }

    // 排序
    if (sortBy === 'rating') {
      query += ' ORDER BY average_rating DESC, rating_count DESC';
    } else if (sortBy === 'newest') {
      query += ' ORDER BY created_at DESC';
    } else {
      query += ' ORDER BY average_rating DESC';
    }

    query += ' LIMIT ? OFFSET ?';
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
    console.error('Get all shops error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取单个店铺详情
const getShopById = async (req, res) => {
  try {
    const shopId = req.params.id;

    const [shops] = await pool.execute(
      `SELECT id, merchant_id, shop_name, shop_logo, shop_photos, shop_type, 
              business_hours, address, latitude, longitude, contact_phone, 
              description, average_rating, rating_count, status, created_at
       FROM shops 
       WHERE id = ? AND status = 'active'`,
      [shopId]
    );

    if (shops.length === 0) {
      return res.status(404).json({
        success: false,
        message: '店铺不存在或已关闭'
      });
    }

    // 记录浏览历史（如果用户已登录）
    if (req.user && req.user.id) {
      await pool.execute(
        'INSERT INTO browsing_history (user_id, shop_id) VALUES (?, ?)',
        [req.user.id, shopId]
      );
    }

    res.json({
      success: true,
      data: {
        shop: shops[0]
      }
    });
  } catch (error) {
    console.error('Get shop by id error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 搜索店铺
const searchShops = async (req, res) => {
  try {
    const { keyword, shopType, page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

    if (!keyword && !shopType) {
      return res.status(400).json({
        success: false,
        message: '请提供搜索关键词或店铺类型'
      });
    }

    let query = `
      SELECT id, shop_name, shop_logo, shop_type, business_hours, address, 
             average_rating, rating_count, status
      FROM shops 
      WHERE status = 'active'
    `;
    let countQuery = 'SELECT COUNT(*) as total FROM shops WHERE status = "active"';
    let queryParams = [];
    let countParams = [];

    if (keyword) {
      const searchPattern = `%${keyword}%`;
      query += ' AND (shop_name LIKE ? OR description LIKE ? OR shop_type LIKE ?)';
      countQuery += ' AND (shop_name LIKE ? OR description LIKE ? OR shop_type LIKE ?)';
      queryParams.push(searchPattern, searchPattern, searchPattern);
      countParams.push(searchPattern, searchPattern, searchPattern);
    }

    if (shopType) {
      query += ' AND shop_type = ?';
      countQuery += ' AND shop_type = ?';
      queryParams.push(shopType);
      countParams.push(shopType);
    }

    query += ' ORDER BY average_rating DESC, rating_count DESC LIMIT ? OFFSET ?';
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
    console.error('Search shops error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 创建店铺
const createShop = async (req, res) => {
  try {
    const userId = req.user.id;
    const {
      shopName,
      shopLogo,
      shopPhotos,
      shopType,
      businessHours,
      address,
      latitude,
      longitude,
      contactPhone,
      description
    } = req.body;

    // 检查用户是否已经有店铺
    const [existingShops] = await pool.execute(
      'SELECT id FROM shops WHERE merchant_id = ?',
      [userId]
    );

    if (existingShops.length > 0) {
      return res.status(400).json({
        success: false,
        message: '您已经有一个店铺，每个商户只能创建一个店铺'
      });
    }

    // 创建店铺
    const [result] = await pool.execute(
      `INSERT INTO shops 
       (merchant_id, shop_name, shop_logo, shop_photos, shop_type, 
        business_hours, address, latitude, longitude, contact_phone, description) 
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      [
        userId,
        shopName,
        shopLogo || null,
        shopPhotos ? JSON.stringify(shopPhotos) : null,
        shopType,
        businessHours || null,
        address,
        latitude || null,
        longitude || null,
        contactPhone || null,
        description || null
      ]
    );

    res.status(201).json({
      success: true,
      message: '店铺创建成功',
      data: {
        shopId: result.insertId
      }
    });
  } catch (error) {
    console.error('Create shop error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取当前商户的店铺信息
const getMyShop = async (req, res) => {
  try {
    const shopId = req.shopId;

    const [shops] = await pool.execute(
      `SELECT id, merchant_id, shop_name, shop_logo, shop_photos, shop_type, 
              business_hours, address, latitude, longitude, contact_phone, 
              description, average_rating, rating_count, status, created_at
       FROM shops 
       WHERE id = ?`,
      [shopId]
    );

    if (shops.length === 0) {
      return res.status(404).json({
        success: false,
        message: '店铺不存在'
      });
    }

    res.json({
      success: true,
      data: {
        shop: shops[0]
      }
    });
  } catch (error) {
    console.error('Get my shop error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 更新店铺信息
const updateShop = async (req, res) => {
  try {
    const shopId = req.shopId;
    const {
      shopName,
      shopLogo,
      shopPhotos,
      shopType,
      businessHours,
      address,
      latitude,
      longitude,
      contactPhone,
      description,
      status
    } = req.body;

    // 构建更新语句
    let updateFields = [];
    let updateValues = [];

    if (shopName) {
      updateFields.push('shop_name = ?');
      updateValues.push(shopName);
    }

    if (shopLogo !== undefined) {
      updateFields.push('shop_logo = ?');
      updateValues.push(shopLogo);
    }

    if (shopPhotos !== undefined) {
      updateFields.push('shop_photos = ?');
      updateValues.push(shopPhotos ? JSON.stringify(shopPhotos) : null);
    }

    if (shopType) {
      updateFields.push('shop_type = ?');
      updateValues.push(shopType);
    }

    if (businessHours !== undefined) {
      updateFields.push('business_hours = ?');
      updateValues.push(businessHours);
    }

    if (address) {
      updateFields.push('address = ?');
      updateValues.push(address);
    }

    if (latitude !== undefined) {
      updateFields.push('latitude = ?');
      updateValues.push(latitude);
    }

    if (longitude !== undefined) {
      updateFields.push('longitude = ?');
      updateValues.push(longitude);
    }

    if (contactPhone !== undefined) {
      updateFields.push('contact_phone = ?');
      updateValues.push(contactPhone);
    }

    if (description !== undefined) {
      updateFields.push('description = ?');
      updateValues.push(description);
    }

    if (status) {
      updateFields.push('status = ?');
      updateValues.push(status);
    }

    if (updateFields.length === 0) {
      return res.status(400).json({
        success: false,
        message: '没有提供要更新的信息'
      });
    }

    updateValues.push(shopId);

    // 执行更新
    await pool.execute(
      `UPDATE shops SET ${updateFields.join(', ')} WHERE id = ?`,
      updateValues
    );

    // 获取更新后的店铺信息
    const [shops] = await pool.execute(
      `SELECT id, shop_name, shop_logo, shop_photos, shop_type, 
              business_hours, address, latitude, longitude, contact_phone, 
              description, status
       FROM shops WHERE id = ?`,
      [shopId]
    );

    res.json({
      success: true,
      message: '店铺信息更新成功',
      data: {
        shop: shops[0]
      }
    });
  } catch (error) {
    console.error('Update shop error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取店铺的评价列表
const getShopReviews = async (req, res) => {
  try {
    const shopId = req.params.id;
    const { page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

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

    // 获取评价列表
    const [reviews] = await pool.execute(
      `SELECT r.id, r.user_id, r.rating, r.content, r.images, r.is_anonymous, 
              r.reply, r.reply_at, r.created_at,
              u.username, u.avatar
       FROM reviews r
       LEFT JOIN users u ON r.user_id = u.id
       WHERE r.shop_id = ? AND r.status = 'active'
       ORDER BY r.created_at DESC
       LIMIT ? OFFSET ?`,
      [shopId, parseInt(limit), parseInt(offset)]
    );

    // 获取评价总数
    const [countResult] = await pool.execute(
      'SELECT COUNT(*) as total FROM reviews WHERE shop_id = ? AND status = "active"',
      [shopId]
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
    console.error('Get shop reviews error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取店铺的优惠券列表
const getShopCoupons = async (req, res) => {
  try {
    const shopId = req.params.id;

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

    // 获取有效的优惠券列表
    const [coupons] = await pool.execute(
      `SELECT id, shop_id, coupon_name, coupon_type, discount_value, min_spend, 
              total_quantity, used_quantity, claimed_quantity, start_date, end_date, 
              usage_type, description, terms_and_conditions, status
       FROM coupons 
       WHERE shop_id = ? AND status = 'active' 
       AND start_date <= CURDATE() AND end_date >= CURDATE()
       AND (total_quantity > claimed_quantity)
       ORDER BY created_at DESC`,
      [shopId]
    );

    res.json({
      success: true,
      data: {
        coupons
      }
    });
  } catch (error) {
    console.error('Get shop coupons error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

module.exports = {
  getAllShops,
  getShopById,
  searchShops,
  createShop,
  getMyShop,
  updateShop,
  getShopReviews,
  getShopCoupons
};
