const { v4: uuidv4 } = require('uuid');
const { appendToLogFile, readJsonFile } = require('./storage');

const ACTION_TYPES = {
  USER_LOGIN: 'user_login',
  USER_REGISTER: 'user_register',
  TEAM_CREATE: 'team_create',
  TEAM_UPDATE: 'team_update',
  TEAM_MEMBER_ADD: 'team_member_add',
  TEAM_MEMBER_UPDATE: 'team_member_update',
  TEAM_MEMBER_REMOVE: 'team_member_remove',
  TASK_CREATE: 'task_create',
  TASK_UPDATE: 'task_update',
  TASK_STATUS_CHANGE: 'task_status_change',
  TASK_ASSIGN: 'task_assign',
  TASK_DELETE: 'task_delete',
};

const TARGET_TYPES = {
  USER: 'user',
  TEAM: 'team',
  TASK: 'task',
};

function createLog(options) {
  return {
    id: uuidv4(),
    operatorId: options.operatorId || null,
    operatorName: options.operatorName || null,
    action: options.action,
    targetType: options.targetType,
    targetId: options.targetId || null,
    targetName: options.targetName || null,
    before: options.before || null,
    after: options.after || null,
    details: options.details || '',
    timestamp: new Date().toISOString(),
    ipAddress: options.ipAddress || 'localhost',
  };
}

async function logAction(options) {
  const log = createLog(options);
  return appendToLogFile(log);
}

async function getLogs(filters = {}) {
  let logs = readJsonFile('logs.json');
  
  if (filters.operatorId) {
    logs = logs.filter(log => log.operatorId === filters.operatorId);
  }
  
  if (filters.targetId) {
    logs = logs.filter(log => log.targetId === filters.targetId);
  }
  
  if (filters.targetType) {
    logs = logs.filter(log => log.targetType === filters.targetType);
  }
  
  if (filters.action) {
    logs = logs.filter(log => log.action === filters.action);
  }
  
  if (filters.startTime) {
    const startTime = new Date(filters.startTime);
    logs = logs.filter(log => new Date(log.timestamp) >= startTime);
  }
  
  if (filters.endTime) {
    const endTime = new Date(filters.endTime);
    logs = logs.filter(log => new Date(log.timestamp) <= endTime);
  }
  
  logs.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
  
  return logs;
}

async function getUserById(userId) {
  const users = readJsonFile('users.json');
  return users.find(u => u.id === userId);
}

async function getTaskById(taskId) {
  const tasks = readJsonFile('tasks.json');
  return tasks.find(t => t.id === taskId);
}

async function getTeamById(teamId) {
  const teams = readJsonFile('teams.json');
  return teams.find(t => t.id === teamId);
}

module.exports = {
  ACTION_TYPES,
  TARGET_TYPES,
  createLog,
  logAction,
  getLogs,
  getUserById,
  getTaskById,
  getTeamById,
};
