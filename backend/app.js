const express = require('express');
const cors = require('cors');
const path = require('path');
require('dotenv').config();

// 创建 Express 应用
const app = express();

// 中间件配置
app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// 静态文件服务
app.use('/uploads', express.static(path.join(__dirname, 'uploads')));

// 路由
app.get('/', (req, res) => {
  res.json({ 
    success: true, 
    message: '本地小众商户引流平台 API 服务',
    version: '1.0.0'
  });
});

// 导入路由模块
const authRoutes = require('./routes/auth');
const merchantRoutes = require('./routes/merchant');
const shopRoutes = require('./routes/shop');
const couponRoutes = require('./routes/coupon');
const reservationRoutes = require('./routes/reservation');
const reviewRoutes = require('./routes/review');
const favoriteRoutes = require('./routes/favorite');
const historyRoutes = require('./routes/history');
const adminRoutes = require('./routes/admin');

// 使用路由
app.use('/api/auth', authRoutes);
app.use('/api/merchant', merchantRoutes);
app.use('/api/shops', shopRoutes);
app.use('/api/coupons', couponRoutes);
app.use('/api/reservations', reservationRoutes);
app.use('/api/reviews', reviewRoutes);
app.use('/api/favorites', favoriteRoutes);
app.use('/api/history', historyRoutes);
app.use('/api/admin', adminRoutes);

// 错误处理中间件
app.use((err, req, res, next) => {
  console.error('Error:', err);
  
  if (err.name === 'ValidationError') {
    return res.status(400).json({
      success: false,
      message: '数据验证失败',
      errors: err.errors
    });
  }

  if (err.code === 'LIMIT_FILE_SIZE') {
    return res.status(400).json({
      success: false,
      message: '文件大小超过限制'
    });
  }

  res.status(500).json({
    success: false,
    message: '服务器内部错误',
    error: process.env.NODE_ENV === 'development' ? err.message : undefined
  });
});

// 404 处理
app.use((req, res) => {
  res.status(404).json({
    success: false,
    message: '请求的资源不存在'
  });
});

// 启动服务器
const PORT = process.env.PORT || 3000;

app.listen(PORT, () => {
  console.log(`服务器运行在端口 ${PORT}`);
  console.log(`API 地址: http://localhost:${PORT}`);
});

module.exports = app;
