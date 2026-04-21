const bcrypt = require('bcryptjs');

let idCounter = 1;
const generateId = () => `id_${Date.now()}_${idCounter++}`;

const db = {
  users: [],
  classes: [],
  students: [],
  attendanceRecords: [],
  leaveApplications: [],
  operationLogs: []
};

const hashPassword = async (password) => {
  const salt = await bcrypt.genSalt(10);
  return await bcrypt.hash(password, salt);
};

const comparePassword = async (candidate, hashed) => {
  return await bcrypt.compare(candidate, hashed);
};

const findById = (collection, id) => {
  return db[collection].find(item => item._id === id);
};

const findOne = (collection, query) => {
  return db[collection].find(item => {
    for (const key in query) {
      if (item[key] !== query[key]) return false;
    }
    return true;
  });
};

const find = (collection, query = {}) => {
  return db[collection].filter(item => {
    for (const key in query) {
      if (query[key]?.$in) {
        if (!query[key].$in.includes(item[key])) return false;
      } else if (query[key]?.$gte || query[key]?.$lte) {
        const itemDate = new Date(item[key]);
        if (query[key].$gte && itemDate < new Date(query[key].$gte)) return false;
        if (query[key].$lte && itemDate > new Date(query[key].$lte)) return false;
      } else if (item[key] !== query[key]) {
        return false;
      }
    }
    return true;
  });
};

const create = async (collection, data) => {
  const newItem = {
    _id: generateId(),
    ...data,
    createdAt: new Date(),
    updatedAt: new Date()
  };
  
  if (collection === 'users' && newItem.password) {
    newItem.password = await hashPassword(newItem.password);
  }
  
  db[collection].push(newItem);
  return { ...newItem, toObject: () => ({ ...newItem }) };
};

const update = (collection, id, data) => {
  const index = db[collection].findIndex(item => item._id === id);
  if (index !== -1) {
    db[collection][index] = {
      ...db[collection][index],
      ...data,
      updatedAt: new Date()
    };
    return { ...db[collection][index], toObject: () => ({ ...db[collection][index] }) };
  }
  return null;
};

const remove = (collection, id) => {
  const index = db[collection].findIndex(item => item._id === id);
  if (index !== -1) {
    return db[collection].splice(index, 1)[0];
  }
  return null;
};

const initSampleData = async () => {
  const hashedPassword = await hashPassword('123456');
  
  const teacher1 = {
    _id: 'teacher_1',
    username: 'teacher1',
    password: hashedPassword,
    role: 'teacher',
    name: '张老师',
    email: 'teacher1@example.com',
    phone: '13800138001',
    createdAt: new Date()
  };
  
  const student1 = {
    _id: 'student_user_1',
    username: 'student1',
    password: hashedPassword,
    role: 'student',
    name: '张三',
    email: 'student1@example.com',
    phone: '13800138011',
    createdAt: new Date()
  };
  
  const student2 = {
    _id: 'student_user_2',
    username: 'student2',
    password: hashedPassword,
    role: 'student',
    name: '李四',
    email: 'student2@example.com',
    phone: '13800138012',
    createdAt: new Date()
  };
  
  db.users.push(teacher1, student1, student2);
  
  const class1 = {
    _id: 'class_1',
    name: '计算机科学1班',
    description: '2024级计算机科学与技术专业',
    teacher: 'teacher_1',
    students: ['student_1', 'student_2'],
    attendanceDates: [],
    createdAt: new Date()
  };
  
  db.classes.push(class1);
  
  const studentData1 = {
    _id: 'student_1',
    name: '张三',
    studentId: '2024001',
    gender: '男',
    phone: '13800138011',
    email: 'student1@example.com',
    class: 'class_1',
    user: 'student_user_1',
    createdAt: new Date()
  };
  
  const studentData2 = {
    _id: 'student_2',
    name: '李四',
    studentId: '2024002',
    gender: '女',
    phone: '13800138012',
    email: 'student2@example.com',
    class: 'class_1',
    user: 'student_user_2',
    createdAt: new Date()
  };
  
  db.students.push(studentData1, studentData2);
  
  console.log('✅ 示例数据已初始化');
  console.log('📌 教师账号: teacher1 / 123456');
  console.log('📌 学生账号: student1 / 123456');
  console.log('📌 学生账号: student2 / 123456');
};

initSampleData();

module.exports = {
  db,
  generateId,
  findById,
  findOne,
  find,
  create,
  update,
  remove,
  comparePassword,
  hashPassword
};
