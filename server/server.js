require('dotenv').config();
const express = require('express');
const cors = require('cors');
const path = require('path');
const connectDB = require('./config/db');

const authRoutes = require('./routes/auth');
const petRoutes = require('./routes/pets');
const dailyRecordRoutes = require('./routes/dailyRecords');
const reminderRoutes = require('./routes/reminders');
const medicalRecordRoutes = require('./routes/medicalRecords');
const postRoutes = require('./routes/posts');
const uploadRoutes = require('./routes/upload');

const app = express();

connectDB();

app.use(cors());
app.use(express.json({ limit: '10mb' }));
app.use(express.urlencoded({ extended: true, limit: '10mb' }));

app.use('/uploads', express.static(path.join(__dirname, 'uploads')));

app.use('/api/auth', authRoutes);
app.use('/api/pets', petRoutes);
app.use('/api/daily-records', dailyRecordRoutes);
app.use('/api/reminders', reminderRoutes);
app.use('/api/medical-records', medicalRecordRoutes);
app.use('/api/posts', postRoutes);
app.use('/api/upload', uploadRoutes);

app.get('/api/health', (req, res) => {
  res.json({ 
    success: true, 
    message: '宠物管理平台服务运行正常',
    timestamp: new Date().toISOString()
  });
});

app.use('*', (req, res) => {
  res.status(404).json({ 
    success: false, 
    message: '请求的资源不存在' 
  });
});

app.use((err, req, res, next) => {
  console.error('服务器错误:', err);
  res.status(500).json({ 
    success: false, 
    message: '服务器内部错误，请稍后重试' 
  });
});

const PORT = process.env.PORT || 5000;

app.listen(PORT, () => {
  console.log(`服务器运行在端口 ${PORT} 上`);
  console.log(`环境: ${process.env.NODE_ENV}`);
  console.log(`API地址: http://localhost:${PORT}/api`);
});