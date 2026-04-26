const mongoose = require('mongoose');
const bcrypt = require('bcryptjs');
require('dotenv').config();

const User = require('../models/User');
const AttendanceRule = require('../models/AttendanceRule');
const Location = require('../models/Location');

const connectDB = async () => {
  try {
    await mongoose.connect(process.env.MONGODB_URI || 'mongodb://localhost:27017/attendance_system', {
      useNewUrlParser: true,
      useUnifiedTopology: true,
    });
    console.log('Connected to MongoDB');
  } catch (error) {
    console.error('MongoDB connection error:', error);
    process.exit(1);
  }
};

const initUsers = async () => {
  console.log('Initializing users...');
  
  const existingAdmin = await User.findOne({ username: 'admin' });
  if (existingAdmin) {
    console.log('Admin user already exists');
    return;
  }

  const hashedPassword = await bcrypt.hash('admin123', 10);
  
  const admin = new User({
    username: 'admin',
    password: hashedPassword,
    name: '系统管理员',
    email: 'admin@company.com',
    phone: '13800138000',
    department: '人事部',
    role: 'admin',
    status: 'active'
  });

  await admin.save();
  console.log('Admin user created: username=admin, password=admin123');

  const approverPassword = await bcrypt.hash('approver123', 10);
  const approver = new User({
    username: 'approver',
    password: approverPassword,
    name: '审批人',
    email: 'approver@company.com',
    phone: '13800138001',
    department: '人事部',
    role: 'approver',
    status: 'active'
  });

  await approver.save();
  console.log('Approver user created: username=approver, password=approver123');

  const employeePassword = await bcrypt.hash('employee123', 10);
  const employee = new User({
    username: 'employee',
    password: employeePassword,
    name: '测试员工',
    email: 'employee@company.com',
    phone: '13800138002',
    department: '技术部',
    role: 'employee',
    status: 'active'
  });

  await employee.save();
  console.log('Employee user created: username=employee, password=employee123');
};

const initRules = async () => {
  console.log('Initializing attendance rules...');

  const existingDefaultRule = await AttendanceRule.findOne({ isDefault: true });
  if (existingDefaultRule) {
    console.log('Default attendance rule already exists');
    return;
  }

  const defaultRule = new AttendanceRule({
    name: '标准考勤规则',
    description: '公司标准考勤规则，适用于所有员工',
    workDays: [1, 2, 3, 4, 5],
    morningShiftStart: '09:00',
    morningShiftEnd: '12:00',
    afternoonShiftStart: '13:30',
    afternoonShiftEnd: '18:00',
    lateThreshold: 5,
    earlyLeaveThreshold: 5,
    absentThreshold: 30,
    workHoursPerDay: 7.5,
    isActive: true,
    isDefault: true
  });

  await defaultRule.save();
  console.log('Default attendance rule created');
};

const initLocations = async () => {
  console.log('Initializing locations...');

  const existingLocations = await Location.countDocuments();
  if (existingLocations > 0) {
    console.log('Locations already exist');
    return;
  }

  const locations = [
    {
      name: '公司总部',
      address: '北京市朝阳区建国路88号SOHO现代城',
      latitude: 39.9042,
      longitude: 116.4074,
      radius: 1000,
      isActive: true,
      description: '公司总部办公地点'
    },
    {
      name: '分公司',
      address: '上海市浦东新区陆家嘴金融贸易区',
      latitude: 31.2304,
      longitude: 121.4737,
      radius: 800,
      isActive: true,
      description: '上海分公司办公地点'
    }
  ];

  await Location.insertMany(locations);
  console.log(`${locations.length} locations created`);
};

const initDatabase = async () => {
  console.log('Starting database initialization...');
  
  await connectDB();
  
  await initUsers();
  await initRules();
  await initLocations();
  
  console.log('Database initialization completed!');
  console.log('\n========================================');
  console.log('默认账户信息:');
  console.log('========================================');
  console.log('管理员:');
  console.log('  用户名: admin');
  console.log('  密码: admin123');
  console.log('审批人:');
  console.log('  用户名: approver');
  console.log('  密码: approver123');
  console.log('员工:');
  console.log('  用户名: employee');
  console.log('  密码: employee123');
  console.log('========================================\n');

  mongoose.connection.close();
  process.exit(0);
};

initDatabase().catch((error) => {
  console.error('Database initialization failed:', error);
  mongoose.connection.close();
  process.exit(1);
});
