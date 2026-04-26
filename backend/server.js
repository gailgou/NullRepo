const express = require('express');
const cors = require('cors');
const mongoose = require('mongoose');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3000;

app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

const MONGODB_URI = process.env.MONGODB_URI || 'mongodb://localhost:27017/attendance_system';

let isDbConnected = false;

mongoose.connect(MONGODB_URI, {
  useNewUrlParser: true,
  useUnifiedTopology: true,
  serverSelectionTimeoutMS: 5000,
  socketTimeoutMS: 45000,
})
.then(() => {
  isDbConnected = true;
  console.log('✅ Connected to MongoDB');
})
.catch((error) => {
  console.error('❌ MongoDB connection error:', error.message);
  console.log('⚠️  后端服务将在无数据库模式下运行，部分功能可能不可用');
});

const db = mongoose.connection;

db.on('error', (error) => {
  console.error('MongoDB error:', error.message);
  isDbConnected = false;
});

db.on('connected', () => {
  console.log('✅ MongoDB reconnected');
  isDbConnected = true;
});

db.on('disconnected', () => {
  console.log('⚠️  MongoDB disconnected');
  isDbConnected = false;
});

app.use((req, res, next) => {
  if (!isDbConnected) {
    return res.status(503).json({
      message: '数据库连接失败，请确保 MongoDB 服务已启动',
      error: 'Database connection unavailable'
    });
  }
  next();
});

const userRoutes = require('./routes/userRoutes');
const attendanceRoutes = require('./routes/attendanceRoutes');
const locationRoutes = require('./routes/locationRoutes');
const ruleRoutes = require('./routes/ruleRoutes');
const statisticsRoutes = require('./routes/statisticsRoutes');
const makeUpCardRoutes = require('./routes/makeUpCardRoutes');

app.use('/api/users', userRoutes);
app.use('/api/attendance', attendanceRoutes);
app.use('/api/locations', locationRoutes);
app.use('/api/rules', ruleRoutes);
app.use('/api/statistics', statisticsRoutes);
app.use('/api/makeupcards', makeUpCardRoutes);

app.get('/', (req, res) => {
  res.json({ message: '考勤打卡系统API服务正在运行' });
});

app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).json({ message: '服务器内部错误', error: err.message });
});

app.listen(PORT, () => {
  console.log(`服务器运行在端口 ${PORT}`);
});
