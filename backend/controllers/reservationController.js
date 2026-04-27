const pool = require('../config/database');

// 创建预约
const createReservation = async (req, res) => {
  try {
    const userId = req.user.id;
    const {
      shopId,
      reservationDate,
      reservationTime,
      peopleCount,
      contactName,
      contactPhone,
      specialRequests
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

    // 检查预约日期是否是过去的日期
    const reservationDateTime = new Date(`${reservationDate}T${reservationTime}`);
    const now = new Date();

    if (reservationDateTime < now) {
      return res.status(400).json({
        success: false,
        message: '预约时间不能是过去的时间'
      });
    }

    // 创建预约
    const [result] = await pool.execute(
      `INSERT INTO reservations 
       (user_id, shop_id, reservation_date, reservation_time, people_count, 
        contact_name, contact_phone, special_requests) 
       VALUES (?, ?, ?, ?, ?, ?, ?, ?)`,
      [
        userId,
        shopId,
        reservationDate,
        reservationTime,
        peopleCount || 1,
        contactName,
        contactPhone,
        specialRequests || null
      ]
    );

    res.status(201).json({
      success: true,
      message: '预约创建成功',
      data: {
        reservationId: result.insertId
      }
    });
  } catch (error) {
    console.error('Create reservation error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取用户的预约列表
const getMyReservations = async (req, res) => {
  try {
    const userId = req.user.id;
    const { status, page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

    let query = `
      SELECT r.*, s.shop_name, s.shop_logo, s.address, s.contact_phone
      FROM reservations r
      JOIN shops s ON r.shop_id = s.id
      WHERE r.user_id = ?
    `;
    let countQuery = `
      SELECT COUNT(*) as total 
      FROM reservations 
      WHERE user_id = ?
    `;
    let queryParams = [userId];
    let countParams = [userId];

    if (status) {
      query += ' AND r.status = ?';
      countQuery += ' AND status = ?';
      queryParams.push(status);
      countParams.push(status);
    }

    query += ' ORDER BY r.reservation_date DESC, r.reservation_time DESC LIMIT ? OFFSET ?';
    queryParams.push(parseInt(limit), parseInt(offset));

    const [reservations] = await pool.execute(query, queryParams);
    const [countResult] = await pool.execute(countQuery, countParams);

    res.json({
      success: true,
      data: {
        reservations,
        total: countResult[0].total,
        page: parseInt(page),
        limit: parseInt(limit)
      }
    });
  } catch (error) {
    console.error('Get my reservations error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取单个预约详情
const getReservationById = async (req, res) => {
  try {
    const userId = req.user.id;
    const reservationId = req.params.id;

    const [reservations] = await pool.execute(
      `SELECT r.*, s.shop_name, s.shop_logo, s.address, s.contact_phone, s.description
       FROM reservations r
       JOIN shops s ON r.shop_id = s.id
       WHERE r.id = ? AND r.user_id = ?`,
      [reservationId, userId]
    );

    if (reservations.length === 0) {
      return res.status(404).json({
        success: false,
        message: '预约不存在'
      });
    }

    res.json({
      success: true,
      data: {
        reservation: reservations[0]
      }
    });
  } catch (error) {
    console.error('Get reservation by id error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 取消预约
const cancelReservation = async (req, res) => {
  try {
    const userId = req.user.id;
    const reservationId = req.params.id;

    // 检查预约是否存在
    const [reservations] = await pool.execute(
      'SELECT * FROM reservations WHERE id = ? AND user_id = ?',
      [reservationId, userId]
    );

    if (reservations.length === 0) {
      return res.status(404).json({
        success: false,
        message: '预约不存在'
      });
    }

    const reservation = reservations[0];

    // 检查预约状态
    if (reservation.status === 'cancelled') {
      return res.status(400).json({
        success: false,
        message: '预约已取消'
      });
    }

    if (reservation.status === 'completed') {
      return res.status(400).json({
        success: false,
        message: '预约已完成，无法取消'
      });
    }

    // 更新预约状态
    await pool.execute(
      'UPDATE reservations SET status = "cancelled" WHERE id = ?',
      [reservationId]
    );

    res.json({
      success: true,
      message: '预约取消成功'
    });
  } catch (error) {
    console.error('Cancel reservation error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取店铺的预约列表
const getShopReservations = async (req, res) => {
  try {
    const shopId = req.shopId;
    const { status, date, page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

    let query = `
      SELECT r.*, u.username, u.avatar, u.email
      FROM reservations r
      JOIN users u ON r.user_id = u.id
      WHERE r.shop_id = ?
    `;
    let countQuery = `
      SELECT COUNT(*) as total 
      FROM reservations 
      WHERE shop_id = ?
    `;
    let queryParams = [shopId];
    let countParams = [shopId];

    if (status) {
      query += ' AND r.status = ?';
      countQuery += ' AND status = ?';
      queryParams.push(status);
      countParams.push(status);
    }

    if (date) {
      query += ' AND r.reservation_date = ?';
      countQuery += ' AND reservation_date = ?';
      queryParams.push(date);
      countParams.push(date);
    }

    query += ' ORDER BY r.reservation_date DESC, r.reservation_time DESC LIMIT ? OFFSET ?';
    queryParams.push(parseInt(limit), parseInt(offset));

    const [reservations] = await pool.execute(query, queryParams);
    const [countResult] = await pool.execute(countQuery, countParams);

    res.json({
      success: true,
      data: {
        reservations,
        total: countResult[0].total,
        page: parseInt(page),
        limit: parseInt(limit)
      }
    });
  } catch (error) {
    console.error('Get shop reservations error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 确认预约
const confirmReservation = async (req, res) => {
  try {
    const shopId = req.shopId;
    const reservationId = req.params.id;

    // 检查预约是否存在
    const [reservations] = await pool.execute(
      'SELECT * FROM reservations WHERE id = ? AND shop_id = ?',
      [reservationId, shopId]
    );

    if (reservations.length === 0) {
      return res.status(404).json({
        success: false,
        message: '预约不存在'
      });
    }

    const reservation = reservations[0];

    // 检查预约状态
    if (reservation.status !== 'pending') {
      return res.status(400).json({
        success: false,
        message: '只能确认待处理的预约'
      });
    }

    // 更新预约状态
    await pool.execute(
      'UPDATE reservations SET status = "confirmed" WHERE id = ?',
      [reservationId]
    );

    res.json({
      success: true,
      message: '预约确认成功'
    });
  } catch (error) {
    console.error('Confirm reservation error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 完成预约
const completeReservation = async (req, res) => {
  try {
    const shopId = req.shopId;
    const reservationId = req.params.id;

    // 检查预约是否存在
    const [reservations] = await pool.execute(
      'SELECT * FROM reservations WHERE id = ? AND shop_id = ?',
      [reservationId, shopId]
    );

    if (reservations.length === 0) {
      return res.status(404).json({
        success: false,
        message: '预约不存在'
      });
    }

    const reservation = reservations[0];

    // 检查预约状态
    if (reservation.status === 'cancelled') {
      return res.status(400).json({
        success: false,
        message: '已取消的预约无法完成'
      });
    }

    if (reservation.status === 'completed') {
      return res.status(400).json({
        success: false,
        message: '预约已完成'
      });
    }

    // 更新预约状态
    await pool.execute(
      'UPDATE reservations SET status = "completed" WHERE id = ?',
      [reservationId]
    );

    res.json({
      success: true,
      message: '预约完成成功'
    });
  } catch (error) {
    console.error('Complete reservation error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

module.exports = {
  createReservation,
  getMyReservations,
  getReservationById,
  cancelReservation,
  getShopReservations,
  confirmReservation,
  completeReservation
};
