const { v4: uuidv4 } = require('uuid');
const { readJsonFile, writeJsonFile } = require('./storage');
const { logAction, ACTION_TYPES, TARGET_TYPES, getUserById, getTeamById } = require('./logService');
const { hasPermission } = require('./teamService');

const PRIORITIES = {
  LOW: 'low',
  MEDIUM: 'medium',
  HIGH: 'high',
  URGENT: 'urgent',
};

const STATUSES = {
  PENDING: 'pending',
  IN_PROGRESS: 'in_progress',
  COMPLETED: 'completed',
  REJECTED: 'rejected',
};

function getTasks() {
  return readJsonFile('tasks.json');
}

function isValidAssignee(team, assigneeId) {
  if (!assigneeId) return true;
  if (assigneeId === team.ownerId) return true;
  return team.members.some(m => m.userId === assigneeId);
}

function createTask(taskData, operatorId) {
  try {
    const tasks = getTasks();
    const teams = readJsonFile('teams.json');
    const team = teams.find(t => t.id === taskData.teamId);
    
    if (!team) {
      return { success: false, message: '团队不存在' };
    }
    
    if (!hasPermission(team, operatorId, 'write')) {
      return { success: false, message: '权限不足' };
    }
    
    if (!isValidAssignee(team, taskData.assigneeId)) {
      return { success: false, message: '指派人不在该团队中' };
    }
    
    const newTask = {
      id: uuidv4(),
      teamId: taskData.teamId,
      title: taskData.title,
      description: taskData.description || '',
      priority: taskData.priority || PRIORITIES.MEDIUM,
      status: STATUSES.PENDING,
      assigneeId: taskData.assigneeId || null,
      creatorId: operatorId,
      dueDate: taskData.dueDate || null,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    };
    
    tasks.push(newTask);
    writeJsonFile('tasks.json', tasks);
    
    const operator = getUserById(operatorId);
    logAction({
      operatorId,
      operatorName: operator.displayName,
      action: ACTION_TYPES.TASK_CREATE,
      targetType: TARGET_TYPES.TASK,
      targetId: newTask.id,
      targetName: newTask.title,
      details: `创建任务: ${newTask.title}，优先级: ${newTask.priority}`,
    });
    
    return { success: true, task: newTask };
  } catch (error) {
    console.error('创建任务失败:', error);
    return { success: false, message: '创建任务失败，请稍后重试' };
  }
}

function updateTask(taskId, updates, operatorId) {
  try {
    const tasks = getTasks();
    const taskIndex = tasks.findIndex(t => t.id === taskId);
    
    if (taskIndex === -1) {
      return { success: false, message: '任务不存在' };
    }
    
    const oldTask = { ...tasks[taskIndex] };
    const teams = readJsonFile('teams.json');
    const team = teams.find(t => t.id === oldTask.teamId);
    
    if (!team) {
      return { success: false, message: '团队不存在' };
    }
    
    if (!hasPermission(team, operatorId, 'write')) {
      return { success: false, message: '权限不足' };
    }
    
    const allowedUpdates = ['title', 'description', 'priority', 'status', 'assigneeId', 'dueDate'];
    const actualUpdates = {};
    
    for (const key of allowedUpdates) {
      if (updates.hasOwnProperty(key)) {
        actualUpdates[key] = updates[key];
      }
    }
    
    if (actualUpdates.hasOwnProperty('assigneeId') && !isValidAssignee(team, actualUpdates.assigneeId)) {
      return { success: false, message: '指派人不在该团队中' };
    }
    
    const updatedTask = {
      ...oldTask,
      ...actualUpdates,
      updatedAt: new Date().toISOString(),
    };
    
    tasks[taskIndex] = updatedTask;
    writeJsonFile('tasks.json', tasks);
    
    const operator = getUserById(operatorId);
    const changes = [];
    
    for (const key in actualUpdates) {
      if (JSON.stringify(oldTask[key]) !== JSON.stringify(actualUpdates[key])) {
        changes.push(`${key}: ${JSON.stringify(oldTask[key])} -> ${JSON.stringify(actualUpdates[key])}`);
      }
    }
    
    if (changes.length > 0) {
      logAction({
        operatorId,
        operatorName: operator.displayName,
        action: ACTION_TYPES.TASK_UPDATE,
        targetType: TARGET_TYPES.TASK,
        targetId: taskId,
        targetName: updatedTask.title,
        before: oldTask,
        after: updatedTask,
        details: `更新任务 ${updatedTask.title}。变更: ${changes.join('; ')}`,
      });
    }
    
    return { success: true, task: updatedTask };
  } catch (error) {
    console.error('更新任务失败:', error);
    return { success: false, message: '更新任务失败，请稍后重试' };
  }
}

function updateTaskStatus(taskId, status, operatorId) {
  try {
    const tasks = getTasks();
    const taskIndex = tasks.findIndex(t => t.id === taskId);
    
    if (taskIndex === -1) {
      return { success: false, message: '任务不存在' };
    }
    
    const oldTask = { ...tasks[taskIndex] };
    const oldStatus = oldTask.status;
    
    if (oldStatus === status) {
      return { success: true, task: oldTask };
    }
    
    const teams = readJsonFile('teams.json');
    const team = teams.find(t => t.id === oldTask.teamId);
    
    if (!team) {
      return { success: false, message: '团队不存在' };
    }
    
    if (!hasPermission(team, operatorId, 'write')) {
      return { success: false, message: '权限不足' };
    }
    
    const updatedTask = {
      ...oldTask,
      status,
      updatedAt: new Date().toISOString(),
    };
    
    tasks[taskIndex] = updatedTask;
    writeJsonFile('tasks.json', tasks);
    
    const operator = getUserById(operatorId);
    const statusLabels = {
      pending: '待处理',
      in_progress: '进行中',
      completed: '已完成',
      rejected: '已驳回',
    };
    
    logAction({
      operatorId,
      operatorName: operator.displayName,
      action: ACTION_TYPES.TASK_STATUS_CHANGE,
      targetType: TARGET_TYPES.TASK,
      targetId: taskId,
      targetName: updatedTask.title,
      before: { status: oldStatus },
      after: { status },
      details: `任务 ${updatedTask.title} 状态变更: ${statusLabels[oldStatus] || oldStatus} -> ${statusLabels[status] || status}`,
    });
    
    return { success: true, task: updatedTask };
  } catch (error) {
    console.error('更新任务状态失败:', error);
    return { success: false, message: '更新任务状态失败，请稍后重试' };
  }
}

function assignTask(taskId, assigneeId, operatorId) {
  try {
    const tasks = getTasks();
    const taskIndex = tasks.findIndex(t => t.id === taskId);
    
    if (taskIndex === -1) {
      return { success: false, message: '任务不存在' };
    }
    
    const oldTask = { ...tasks[taskIndex] };
    const oldAssigneeId = oldTask.assigneeId;
    
    const teams = readJsonFile('teams.json');
    const team = teams.find(t => t.id === oldTask.teamId);
    
    if (!team) {
      return { success: false, message: '团队不存在' };
    }
    
    if (!hasPermission(team, operatorId, 'write')) {
      return { success: false, message: '权限不足' };
    }
    
    if (assigneeId && assigneeId !== team.ownerId) {
      const isMember = team.members.some(m => m.userId === assigneeId);
      if (!isMember) {
        return { success: false, message: '指派人不在该团队中' };
      }
    }
    
    const updatedTask = {
      ...oldTask,
      assigneeId,
      updatedAt: new Date().toISOString(),
    };
    
    tasks[taskIndex] = updatedTask;
    writeJsonFile('tasks.json', tasks);
    
    const operator = getUserById(operatorId);
    const oldAssignee = oldAssigneeId ? getUserById(oldAssigneeId) : null;
    const newAssignee = assigneeId ? getUserById(assigneeId) : null;
    
    logAction({
      operatorId,
      operatorName: operator.displayName,
      action: ACTION_TYPES.TASK_ASSIGN,
      targetType: TARGET_TYPES.TASK,
      targetId: taskId,
      targetName: updatedTask.title,
      before: { assigneeId: oldAssigneeId },
      after: { assigneeId },
      details: `任务 ${updatedTask.title} 指派变更: ${oldAssignee?.displayName || '未指派'} -> ${newAssignee?.displayName || '未指派'}`,
    });
    
    return { success: true, task: updatedTask };
  } catch (error) {
    console.error('指派任务失败:', error);
    return { success: false, message: '指派任务失败，请稍后重试' };
  }
}

module.exports = {
  PRIORITIES,
  STATUSES,
  getTasks,
  createTask,
  updateTask,
  updateTaskStatus,
  assignTask,
};
