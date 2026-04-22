const { v4: uuidv4 } = require('uuid');
const bcrypt = require('bcryptjs');
const { readJsonFile, writeJsonFile } = require('./storage');
const { logAction, ACTION_TYPES, TARGET_TYPES, getUserById } = require('./logService');

const SALT_ROUNDS = 10;

async function register(username, password, displayName) {
  try {
    const users = readJsonFile('users.json');
    
    const existingUser = users.find(u => u.username.toLowerCase() === username.toLowerCase());
    if (existingUser) {
      return { success: false, message: '用户名已存在' };
    }
    
    const passwordHash = await bcrypt.hash(password, SALT_ROUNDS);
    
    const newUser = {
      id: uuidv4(),
      username,
      passwordHash,
      displayName: displayName || username,
      createdAt: new Date().toISOString(),
      lastLoginAt: null,
    };
    
    users.push(newUser);
    writeJsonFile('users.json', users);
    
    await logAction({
      operatorId: newUser.id,
      operatorName: newUser.displayName,
      action: ACTION_TYPES.USER_REGISTER,
      targetType: TARGET_TYPES.USER,
      targetId: newUser.id,
      targetName: newUser.username,
      details: `用户 ${newUser.username} 注册成功`,
    });
    
    const { passwordHash: _, ...userWithoutPassword } = newUser;
    return { success: true, user: userWithoutPassword };
  } catch (error) {
    console.error('注册失败:', error);
    return { success: false, message: '注册失败，请稍后重试' };
  }
}

async function login(username, password) {
  try {
    const users = readJsonFile('users.json');
    
    const user = users.find(u => u.username.toLowerCase() === username.toLowerCase());
    if (!user) {
      return { success: false, message: '用户名或密码错误' };
    }
    
    const isPasswordValid = await bcrypt.compare(password, user.passwordHash);
    if (!isPasswordValid) {
      return { success: false, message: '用户名或密码错误' };
    }
    
    user.lastLoginAt = new Date().toISOString();
    writeJsonFile('users.json', users);
    
    await logAction({
      operatorId: user.id,
      operatorName: user.displayName,
      action: ACTION_TYPES.USER_LOGIN,
      targetType: TARGET_TYPES.USER,
      targetId: user.id,
      targetName: user.username,
      details: `用户 ${user.username} 登录成功`,
    });
    
    const { passwordHash: _, ...userWithoutPassword } = user;
    return { success: true, user: userWithoutPassword };
  } catch (error) {
    console.error('登录失败:', error);
    return { success: false, message: '登录失败，请稍后重试' };
  }
}

function getAllUsers() {
  const users = readJsonFile('users.json');
  return users.map(({ passwordHash: _, ...user }) => user);
}

function getUserById(userId) {
  const users = readJsonFile('users.json');
  const user = users.find(u => u.id === userId);
  if (user) {
    const { passwordHash: _, ...userWithoutPassword } = user;
    return userWithoutPassword;
  }
  return null;
}

module.exports = {
  register,
  login,
  getAllUsers,
  getUserById,
};
