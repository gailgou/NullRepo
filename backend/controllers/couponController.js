const pool = require('../config/database');

// 获取所有可用优惠券
const getAvailableCoupons = async (req, res) => {
  try {
    const { shopType, page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

    let query = `
      SELECT c.*, s.shop_name, s.shop_logo, s.shop_type
      FROM coupons c
      JOIN shops s ON c.shop_id = s.id
      WHERE c.status = 'active' 
      AND s.status = 'active'
      AND c.start_date <= CURDATE() 
      AND c.end_date >= CURDATE()
      AND c.total_quantity > c.claimed_quantity
    `;
    let countQuery = `
      SELECT COUNT(*) as total 
      FROM coupons c
      JOIN shops s ON c.shop_id = s.id
      WHERE c.status = 'active' 
      AND s.status = 'active'
      AND c.start_date <= CURDATE() 
      AND c.end_date >= CURDATE()
      AND c.total_quantity > c.claimed_quantity
    `;
    let queryParams = [];
    let countParams = [];

    if (shopType) {
      query += ' AND s.shop_type = ?';
      countQuery += ' AND s.shop_type = ?';
      queryParams.push(shopType);
      countParams.push(shopType);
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
    console.error('Get available coupons error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取单个优惠券详情
const getCouponById = async (req, res) => {
  try {
    const couponId = req.params.id;

    const [coupons] = await pool.execute(
      `SELECT c.*, s.shop_name, s.shop_logo, s.shop_type, s.address, s.contact_phone
       FROM coupons c
       JOIN shops s ON c.shop_id = s.id
       WHERE c.id = ?`,
      [couponId]
    );

    if (coupons.length === 0) {
      return res.status(404).json({
        success: false,
        message: '优惠券不存在'
      });
    }

    res.json({
      success: true,
      data: {
        coupon: coupons[0]
      }
    });
  } catch (error) {
    console.error('Get coupon by id error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 领取优惠券
const claimCoupon = async (req, res) => {
  try {
    const userId = req.user.id;
    const couponId = req.params.id;

    // 检查优惠券是否存在
    const [coupons] = await pool.execute(
      `SELECT c.*, s.status as shop_status
       FROM coupons c
       JOIN shops s ON c.shop_id = s.id
       WHERE c.id = ?`,
      [couponId]
    );

    if (coupons.length === 0) {
      return res.status(404).json({
        success: false,
        message: '优惠券不存在'
      });
    }

    const coupon = coupons[0];

    // 检查店铺状态
    if (coupon.shop_status !== 'active') {
      return res.status(400).json({
        success: false,
        message: '该店铺已关闭，无法领取优惠券'
      });
    }

    // 检查优惠券状态
    if (coupon.status !== 'active') {
      return res.status(400).json({
        success: false,
        message: '优惠券已失效'
      });
    }

    // 检查优惠券是否在有效期内
    const today = new Date();
    const startDate = new Date(coupon.start_date);
    const endDate = new Date(coupon.end_date);

    if (today < startDate || today > endDate) {
      return res.status(400).json({
        success: false,
        message: '优惠券不在有效期内'
      });
    }

    // 检查优惠券是否还有库存
    if (coupon.claimed_quantity >= coupon.total_quantity) {
      return res.status(400).json({
        success: false,
        message: '优惠券已被领完'
      });
    }

    // 检查用户是否已经领取过该优惠券
    const [existingClaims] = await pool.execute(
      'SELECT id FROM user_coupons WHERE user_id = ? AND coupon_id = ?',
      [userId, couponId]
    );

    if (existingClaims.length > 0) {
      return res.status(400).json({
        success: false,
        message: '您已经领取过该优惠券'
      });
    }

    // 开始事务
    const connection = await pool.getConnection();
    await connection.beginTransaction();

    try {
      // 创建用户优惠券记录
      await connection.execute(
        'INSERT INTO user_coupons (user_id, coupon_id) VALUES (?, ?)',
        [userId, couponId]
      );

      // 更新优惠券领取数量
      await connection.execute(
        'UPDATE coupons SET claimed_quantity = claimed_quantity + 1 WHERE id = ?',
        [couponId]
      );

      await connection.commit();

      res.json({
        success: true,
        message: '优惠券领取成功'
      });
    } catch (error) {
      await connection.rollback();
      throw error;
    } finally {
      connection.release();
    }
  } catch (error) {
    console.error('Claim coupon error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取当前用户的优惠券列表
const getMyCoupons = async (req, res) => {
  try {
    const userId = req.user.id;
    const { status, page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

    let query = `
      SELECT uc.*, c.*, s.shop_name, s.shop_logo
      FROM user_coupons uc
      JOIN coupons c ON uc.coupon_id = c.id
      JOIN shops s ON c.shop_id = s.id
      WHERE uc.user_id = ?
    `;
    let countQuery = `
      SELECT COUNT(*) as total 
      FROM user_coupons uc
      JOIN coupons c ON uc.coupon_id = c.id
      WHERE uc.user_id = ?
    `;
    let queryParams = [userId];
    let countParams = [userId];

    if (status) {
      query += ' AND uc.status = ?';
      countQuery += ' AND uc.status = ?';
      queryParams.push(status);
      countParams.push(status);
    }

    query += ' ORDER BY uc.claimed_at DESC LIMIT ? OFFSET ?';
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
    console.error('Get my coupons error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 使用/核销优惠券
const useCoupon = async (req, res) => {
  try {
    const userId = req.user.id;
    const userCouponId = req.params.id;

    // 检查用户优惠券是否存在
    const [userCoupons] = await pool.execute(
      `SELECT uc.*, c.*, s.id as shop_id, s.shop_name
       FROM user_coupons uc
       JOIN coupons c ON uc.coupon_id = c.id
       JOIN shops s ON c.shop_id = s.id
       WHERE uc.id = ? AND uc.user_id = ?`,
      [userCouponId, userId]
    );

    if (userCoupons.length === 0) {
      return res.status(404).json({
        success: false,
        message: '优惠券不存在'
      });
    }

    const userCoupon = userCoupons[0];

    // 检查优惠券状态
    if (userCoupon.status === 'used') {
      return res.status(400).json({
        success: false,
        message: '优惠券已使用'
      });
    }

    if (userCoupon.status === 'expired') {
      return res.status(400).json({
        success: false,
        message: '优惠券已过期'
      });
    }

    // 检查优惠券是否在有效期内
    const today = new Date();
    const endDate = new Date(userCoupon.end_date);

    if (today > endDate) {
      // 更新优惠券状态为过期
      await pool.execute(
        'UPDATE user_coupons SET status = "expired" WHERE id = ?',
        [userCouponId]
      );

      return res.status(400).json({
        success: false,
        message: '优惠券已过期'
      });
    }

    // 这里可以添加更多使用逻辑，比如验证使用金额等
    // 简单起见，这里直接标记为已使用

    // 开始事务
    const connection = await pool.getConnection();
    await connection.beginTransaction();

    try {
      // 更新用户优惠券状态
      await connection.execute(
        'UPDATE user_coupons SET status = "used", used_at = NOW() WHERE id = ?',
        [userCouponId]
      );

      // 更新优惠券使用数量
      await connection.execute(
        'UPDATE coupons SET used_quantity = used_quantity + 1 WHERE id = ?',
        [userCoupon.coupon_id]
      );

      await connection.commit();

      res.json({
        success: true,
        message: '优惠券使用成功',
        data: {
          couponId: userCouponId,
          usedAt: new Date()
        }
      });
    } catch (error) {
      await connection.rollback();
      throw error;
    } finally {
      connection.release();
    }
  } catch (error) {
    console.error('Use coupon error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 商户核销优惠券
const verifyCoupon = async (req, res) => {
  try {
    const shopId = req.shopId;
    const { couponCode } = req.body;

    // 这里简单实现，实际应用中可能需要更复杂的券码生成和验证逻辑
    // 这里假设 couponCode 是 user_coupons 的 id
    const [userCoupons] = await pool.execute(
      `SELECT uc.*, c.*, s.id as shop_id
       FROM user_coupons uc
       JOIN coupons c ON uc.coupon_id = c.id
       JOIN shops s ON c.shop_id = s.id
       WHERE uc.id = ? AND s.id = ?`,
      [couponCode, shopId]
    );

    if (userCoupons.length === 0) {
      return res.status(404).json({
        success: false,
        message: '优惠券不存在或不属于此店铺'
      });
    }

    const userCoupon = userCoupons[0];

    // 检查优惠券状态
    if (userCoupon.status === 'used') {
      return res.status(400).json({
        success: false,
        message: '优惠券已使用'
      });
    }

    if (userCoupon.status === 'expired') {
      return res.status(400).json({
        success: false,
        message: '优惠券已过期'
      });
    }

    // 检查优惠券是否在有效期内
    const today = new Date();
    const endDate = new Date(userCoupon.end_date);

    if (today > endDate) {
      return res.status(400).json({
        success: false,
        message: '优惠券已过期'
      });
    }

    // 开始事务
    const connection = await pool.getConnection();
    await connection.beginTransaction();

    try {
      // 更新用户优惠券状态
      await connection.execute(
        'UPDATE user_coupons SET status = "used", used_at = NOW() WHERE id = ?',
        [couponCode]
      );

      // 更新优惠券使用数量
      await connection.execute(
        'UPDATE coupons SET used_quantity = used_quantity + 1 WHERE id = ?',
        [userCoupon.coupon_id]
      );

      await connection.commit();

      res.json({
        success: true,
        message: '优惠券核销成功',
        data: {
          couponId: couponCode,
          couponName: userCoupon.coupon_name,
          discountValue: userCoupon.discount_value,
          usedAt: new Date()
        }
      });
    } catch (error) {
      await connection.rollback();
      throw error;
    } finally {
      connection.release();
    }
  } catch (error) {
    console.error('Verify coupon error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 商户发布优惠券
const createCoupon = async (req, res) => {
  try {
    const shopId = req.shopId;
    const {
      couponName,
      couponType,
      discountValue,
      minSpend,
      totalQuantity,
      startDate,
      endDate,
      usageType,
      description,
      termsAndConditions
    } = req.body;

    // 检查结束日期是否晚于开始日期
    if (new Date(endDate) <= new Date(startDate)) {
      return res.status(400).json({
        success: false,
        message: '结束日期必须晚于开始日期'
      });
    }

    // 创建优惠券
    const [result] = await pool.execute(
      `INSERT INTO coupons 
       (shop_id, coupon_name, coupon_type, discount_value, min_spend, 
        total_quantity, start_date, end_date, usage_type, description, 
        terms_and_conditions) 
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      [
        shopId,
        couponName,
        couponType,
        discountValue,
        minSpend || 0,
        totalQuantity,
        startDate,
        endDate,
        usageType || 'once',
        description || null,
        termsAndConditions || null
      ]
    );

    res.status(201).json({
      success: true,
      message: '优惠券发布成功',
      data: {
        couponId: result.insertId
      }
    });
  } catch (error) {
    console.error('Create coupon error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 商户获取自己的优惠券列表
const getMerchantCoupons = async (req, res) => {
  try {
    const shopId = req.shopId;
    const { status, page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

    let query = `
      SELECT *
      FROM coupons 
      WHERE shop_id = ?
    `;
    let countQuery = 'SELECT COUNT(*) as total FROM coupons WHERE shop_id = ?';
    let queryParams = [shopId];
    let countParams = [shopId];

    if (status) {
      query += ' AND status = ?';
      countQuery += ' AND status = ?';
      queryParams.push(status);
      countParams.push(status);
    }

    query += ' ORDER BY created_at DESC LIMIT ? OFFSET ?';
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
    console.error('Get merchant coupons error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 商户更新优惠券
const updateCoupon = async (req, res) => {
  try {
    const shopId = req.shopId;
    const couponId = req.params.id;
    const {
      couponName,
      couponType,
      discountValue,
      minSpend,
      totalQuantity,
      startDate,
      endDate,
      usageType,
      description,
      termsAndConditions,
      status
    } = req.body;

    // 检查优惠券是否存在且属于当前商户
    const [coupons] = await pool.execute(
      'SELECT id FROM coupons WHERE id = ? AND shop_id = ?',
      [couponId, shopId]
    );

    if (coupons.length === 0) {
      return res.status(404).json({
        success: false,
        message: '优惠券不存在或您没有权限修改'
      });
    }

    // 构建更新语句
    let updateFields = [];
    let updateValues = [];

    if (couponName) {
      updateFields.push('coupon_name = ?');
      updateValues.push(couponName);
    }

    if (couponType) {
      updateFields.push('coupon_type = ?');
      updateValues.push(couponType);
    }

    if (discountValue !== undefined) {
      updateFields.push('discount_value = ?');
      updateValues.push(discountValue);
    }

    if (minSpend !== undefined) {
      updateFields.push('min_spend = ?');
      updateValues.push(minSpend);
    }

    if (totalQuantity !== undefined) {
      updateFields.push('total_quantity = ?');
      updateValues.push(totalQuantity);
    }

    if (startDate) {
      updateFields.push('start_date = ?');
      updateValues.push(startDate);
    }

    if (endDate) {
      updateFields.push('end_date = ?');
      updateValues.push(endDate);
    }

    if (usageType) {
      updateFields.push('usage_type = ?');
      updateValues.push(usageType);
    }

    if (description !== undefined) {
      updateFields.push('description = ?');
      updateValues.push(description);
    }

    if (termsAndConditions !== undefined) {
      updateFields.push('terms_and_conditions = ?');
      updateValues.push(termsAndConditions);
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

    updateValues.push(couponId);

    // 执行更新
    await pool.execute(
      `UPDATE coupons SET ${updateFields.join(', ')} WHERE id = ?`,
      updateValues
    );

    res.json({
      success: true,
      message: '优惠券更新成功'
    });
  } catch (error) {
    console.error('Update coupon error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 商户删除优惠券
const deleteCoupon = async (req, res) => {
  try {
    const shopId = req.shopId;
    const couponId = req.params.id;

    // 检查优惠券是否存在且属于当前商户
    const [coupons] = await pool.execute(
      'SELECT id FROM coupons WHERE id = ? AND shop_id = ?',
      [couponId, shopId]
    );

    if (coupons.length === 0) {
      return res.status(404).json({
        success: false,
        message: '优惠券不存在或您没有权限删除'
      });
    }

    // 检查是否有用户已领取该优惠券
    const [userCoupons] = await pool.execute(
      'SELECT id FROM user_coupons WHERE coupon_id = ? AND status = "available"',
      [couponId]
    );

    if (userCoupons.length > 0) {
      return res.status(400).json({
        success: false,
        message: '该优惠券已有用户领取，无法删除'
      });
    }

    // 删除优惠券
    await pool.execute(
      'DELETE FROM coupons WHERE id = ?',
      [couponId]
    );

    res.json({
      success: true,
      message: '优惠券删除成功'
    });
  } catch (error) {
    console.error('Delete coupon error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

module.exports = {
  getAvailableCoupons,
  getCouponById,
  claimCoupon,
  getMyCoupons,
  useCoupon,
  verifyCoupon,
  createCoupon,
  getMerchantCoupons,
  updateCoupon,
  deleteCoupon
};
