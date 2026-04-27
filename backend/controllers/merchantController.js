const pool = require('../config/database');

// 提交商户资质申请
const submitApplication = async (req, res) => {
  try {
    const userId = req.user.id;
    const {
      businessName,
      businessLicense,
      legalPerson,
      idCard,
      idCardFront,
      idCardBack,
      contactPhone,
      contactEmail,
      businessType,
      businessDescription
    } = req.body;

    // 检查用户是否已经提交过申请
    const [existingApplication] = await pool.execute(
      'SELECT id FROM merchant_applications WHERE user_id = ?',
      [userId]
    );

    if (existingApplication.length > 0) {
      // 检查是否有未处理的申请
      const [pendingApplication] = await pool.execute(
        'SELECT id, status FROM merchant_applications WHERE user_id = ? AND status = "pending"',
        [userId]
      );

      if (pendingApplication.length > 0) {
        return res.status(400).json({
          success: false,
          message: '您已有待审核的商户申请，请等待审核结果'
        });
      }

      // 如果申请被拒绝，可以重新提交
      const [rejectedApplication] = await pool.execute(
        'SELECT id FROM merchant_applications WHERE user_id = ? AND status = "rejected"',
        [userId]
      );

      if (rejectedApplication.length > 0) {
        // 删除被拒绝的申请，允许重新提交
        await pool.execute(
          'DELETE FROM merchant_applications WHERE user_id = ? AND status = "rejected"',
          [userId]
        );
      }
    }

    // 检查用户是否已经是商户
    const [user] = await pool.execute(
      'SELECT role FROM users WHERE id = ?',
      [userId]
    );

    if (user[0].role === 'merchant') {
      return res.status(400).json({
        success: false,
        message: '您已经是商户，无需再次申请'
      });
    }

    // 创建商户申请
    const [result] = await pool.execute(
      `INSERT INTO merchant_applications 
       (user_id, business_name, business_license, legal_person, id_card, 
        id_card_front, id_card_back, contact_phone, contact_email, 
        business_type, business_description) 
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      [
        userId,
        businessName,
        businessLicense,
        legalPerson,
        idCard,
        idCardFront,
        idCardBack,
        contactPhone,
        contactEmail || null,
        businessType,
        businessDescription || null
      ]
    );

    res.status(201).json({
      success: true,
      message: '商户资质申请提交成功，请等待审核',
      data: {
        applicationId: result.insertId,
        status: 'pending'
      }
    });
  } catch (error) {
    console.error('Submit application error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取当前用户的商户申请状态
const getApplicationStatus = async (req, res) => {
  try {
    const userId = req.user.id;

    const [applications] = await pool.execute(
      `SELECT id, business_name, business_type, status, rejection_reason, 
              submitted_at, reviewed_at 
       FROM merchant_applications 
       WHERE user_id = ? 
       ORDER BY submitted_at DESC 
       LIMIT 1`,
      [userId]
    );

    if (applications.length === 0) {
      return res.json({
        success: true,
        data: {
          hasApplication: false,
          application: null
        }
      });
    }

    res.json({
      success: true,
      data: {
        hasApplication: true,
        application: applications[0]
      }
    });
  } catch (error) {
    console.error('Get application status error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 获取所有商户申请（管理员）
const getAllApplications = async (req, res) => {
  try {
    const { status, page = 1, limit = 10 } = req.query;
    const offset = (page - 1) * limit;

    let query = `
      SELECT ma.*, u.username, u.email 
      FROM merchant_applications ma
      JOIN users u ON ma.user_id = u.id
    `;
    let countQuery = `SELECT COUNT(*) as total FROM merchant_applications`;
    let queryParams = [];
    let countParams = [];

    if (status) {
      query += ' WHERE ma.status = ?';
      countQuery += ' WHERE status = ?';
      queryParams.push(status);
      countParams.push(status);
    }

    query += ' ORDER BY ma.submitted_at DESC LIMIT ? OFFSET ?';
    queryParams.push(parseInt(limit), parseInt(offset));

    const [applications] = await pool.execute(query, queryParams);
    const [countResult] = await pool.execute(countQuery, countParams);

    res.json({
      success: true,
      data: {
        applications,
        total: countResult[0].total,
        page: parseInt(page),
        limit: parseInt(limit)
      }
    });
  } catch (error) {
    console.error('Get all applications error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

// 审核商户申请（管理员）
const reviewApplication = async (req, res) => {
  try {
    const applicationId = req.params.id;
    const { status, rejectionReason } = req.body;
    const adminId = req.user.id;

    // 检查申请是否存在
    const [applications] = await pool.execute(
      'SELECT * FROM merchant_applications WHERE id = ?',
      [applicationId]
    );

    if (applications.length === 0) {
      return res.status(404).json({
        success: false,
        message: '商户申请不存在'
      });
    }

    const application = applications[0];

    // 检查申请状态
    if (application.status !== 'pending') {
      return res.status(400).json({
        success: false,
        message: '该申请已被审核，无法再次审核'
      });
    }

    // 开始事务
    const connection = await pool.getConnection();
    await connection.beginTransaction();

    try {
      // 更新申请状态
      await connection.execute(
        `UPDATE merchant_applications 
         SET status = ?, rejection_reason = ?, reviewed_at = NOW(), reviewed_by = ? 
         WHERE id = ?`,
        [status, rejectionReason || null, adminId, applicationId]
      );

      // 如果审核通过，将用户角色更新为商户
      if (status === 'approved') {
        await connection.execute(
          'UPDATE users SET role = "merchant" WHERE id = ?',
          [application.user_id]
        );
      }

      await connection.commit();

      res.json({
        success: true,
        message: status === 'approved' ? '商户申请已通过' : '商户申请已拒绝',
        data: {
          applicationId,
          status
        }
      });
    } catch (error) {
      await connection.rollback();
      throw error;
    } finally {
      connection.release();
    }
  } catch (error) {
    console.error('Review application error:', error);
    res.status(500).json({
      success: false,
      message: '服务器内部错误'
    });
  }
};

module.exports = {
  submitApplication,
  getApplicationStatus,
  getAllApplications,
  reviewApplication
};
