const fs = require('fs');
const path = require('path');
const { dialog, app } = require('electron');
const { readJsonFile } = require('./storage');
const { getUserById, getTeamById } = require('./logService');

function formatDate(dateString) {
  if (!dateString) return '-';
  const date = new Date(dateString);
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  const hours = String(date.getHours()).padStart(2, '0');
  const minutes = String(date.getMinutes()).padStart(2, '0');
  const seconds = String(date.getSeconds()).padStart(2, '0');
  return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`;
}

function getPriorityLabel(priority) {
  const labels = {
    low: '低',
    medium: '中',
    high: '高',
    urgent: '紧急',
  };
  return labels[priority] || priority;
}

function getStatusLabel(status) {
  const labels = {
    pending: '待处理',
    in_progress: '进行中',
    completed: '已完成',
    rejected: '已驳回',
  };
  return labels[status] || status;
}

function getActionLabel(action) {
  const labels = {
    user_login: '用户登录',
    user_register: '用户注册',
    team_create: '创建团队',
    team_update: '更新团队',
    team_member_add: '添加团队成员',
    team_member_update: '更新成员角色',
    team_member_remove: '移除团队成员',
    task_create: '创建任务',
    task_update: '更新任务',
    task_status_change: '变更任务状态',
    task_assign: '指派任务',
    task_delete: '删除任务',
  };
  return labels[action] || action;
}

function getTargetTypeLabel(targetType) {
  const labels = {
    user: '用户',
    team: '团队',
    task: '任务',
  };
  return labels[targetType] || targetType;
}

async function exportTasksReport(teamId, filters = {}) {
  try {
    let tasks = readJsonFile('tasks.json');
    
    if (teamId) {
      tasks = tasks.filter(t => t.teamId === teamId);
    }
    
    if (filters.status) {
      tasks = tasks.filter(t => t.status === filters.status);
    }
    
    if (filters.priority) {
      tasks = tasks.filter(t => t.priority === filters.priority);
    }
    
    if (filters.assigneeId) {
      tasks = tasks.filter(t => t.assigneeId === filters.assigneeId);
    }
    
    if (filters.creatorId) {
      tasks = tasks.filter(t => t.creatorId === filters.creatorId);
    }
    
    const { filePath } = await dialog.showSaveDialog({
      title: '导出任务报表',
      defaultPath: path.join(app.getPath('desktop'), `任务报表_${new Date().toISOString().slice(0, 10)}.csv`),
      filters: [
        { name: 'CSV 文件', extensions: ['csv'] },
        { name: '所有文件', extensions: ['*'] },
      ],
    });
    
    if (!filePath) {
      return { success: false, message: '用户取消导出' };
    }
    
    const headers = [
      '任务ID', '任务标题', '描述', '优先级', '状态',
      '指派人', '创建人', '截止时间', '创建时间', '更新时间'
    ];
    
    const rows = tasks.map(task => {
      const assignee = task.assigneeId ? getUserById(task.assigneeId) : null;
      const creator = task.creatorId ? getUserById(task.creatorId) : null;
      
      return [
        task.id,
        `"${task.title.replace(/"/g, '""')}"`,
        `"${(task.description || '').replace(/"/g, '""')}"`,
        getPriorityLabel(task.priority),
        getStatusLabel(task.status),
        assignee ? assignee.displayName : '未指派',
        creator ? creator.displayName : '未知',
        formatDate(task.dueDate),
        formatDate(task.createdAt),
        formatDate(task.updatedAt),
      ].join(',');
    });
    
    const csvContent = [headers.join(','), ...rows].join('\n');
    fs.writeFileSync(filePath, '\ufeff' + csvContent, 'utf-8');
    
    return { success: true, filePath };
  } catch (error) {
    console.error('导出任务报表失败:', error);
    return { success: false, message: '导出失败: ' + error.message };
  }
}

async function exportLogsReport(filters = {}) {
  try {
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
    
    const { filePath } = await dialog.showSaveDialog({
      title: '导出操作日志',
      defaultPath: path.join(app.getPath('desktop'), `操作日志_${new Date().toISOString().slice(0, 10)}.csv`),
      filters: [
        { name: 'CSV 文件', extensions: ['csv'] },
        { name: '所有文件', extensions: ['*'] },
      ],
    });
    
    if (!filePath) {
      return { success: false, message: '用户取消导出' };
    }
    
    const headers = [
      '日志ID', '操作人', '操作类型', '目标类型', '目标名称',
      '操作详情', '操作时间'
    ];
    
    const rows = logs.map(log => {
      return [
        log.id,
        log.operatorName || '未知',
        getActionLabel(log.action),
        getTargetTypeLabel(log.targetType),
        log.targetName || '-',
        `"${(log.details || '').replace(/"/g, '""')}"`,
        formatDate(log.timestamp),
      ].join(',');
    });
    
    const csvContent = [headers.join(','), ...rows].join('\n');
    fs.writeFileSync(filePath, '\ufeff' + csvContent, 'utf-8');
    
    return { success: true, filePath };
  } catch (error) {
    console.error('导出操作日志失败:', error);
    return { success: false, message: '导出失败: ' + error.message };
  }
}

module.exports = {
  exportTasksReport,
  exportLogsReport,
  formatDate,
};
