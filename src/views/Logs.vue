<template>
  <div class="logs-page">
    <div class="page-header">
      <h2>操作日志</h2>
      <button @click="exportLogs" class="btn btn-primary">
        📥 导出日志
      </button>
    </div>
    
    <div class="filters">
      <div class="filter-item">
        <label>操作类型</label>
        <select v-model="filters.action" class="filter-select">
          <option value="">全部</option>
          <option value="user_login">用户登录</option>
          <option value="user_register">用户注册</option>
          <option value="team_create">创建团队</option>
          <option value="team_member_add">添加团队成员</option>
          <option value="team_member_update">更新成员角色</option>
          <option value="team_member_remove">移除团队成员</option>
          <option value="task_create">创建任务</option>
          <option value="task_update">更新任务</option>
          <option value="task_status_change">变更任务状态</option>
          <option value="task_assign">指派任务</option>
        </select>
      </div>
      <div class="filter-item">
        <label>目标类型</label>
        <select v-model="filters.targetType" class="filter-select">
          <option value="">全部</option>
          <option value="user">用户</option>
          <option value="team">团队</option>
          <option value="task">任务</option>
        </select>
      </div>
      <div class="filter-item">
        <label>操作人</label>
        <select v-model="filters.operatorId" class="filter-select">
          <option value="">全部</option>
          <option value="me">我自己</option>
          <option v-for="user in allUsers" :key="user.id" :value="user.id">
            {{ user.displayName || user.username }}
          </option>
        </select>
      </div>
      <div class="filter-item">
        <label>开始时间</label>
        <input v-model="filters.startTime" type="datetime-local" class="filter-datetime" />
      </div>
      <div class="filter-item">
        <label>结束时间</label>
        <input v-model="filters.endTime" type="datetime-local" class="filter-datetime" />
      </div>
      <div class="filter-actions">
        <button @click="loadLogs" class="btn btn-secondary">
          🔍 筛选
        </button>
        <button @click="resetFilters" class="btn btn-secondary">
          重置
        </button>
      </div>
    </div>
    
    <div v-if="loading" class="loading">
      加载中...
    </div>
    
    <div v-else-if="logs.length === 0" class="empty-state">
      <div class="empty-icon">📊</div>
      <h3>暂无日志记录</h3>
      <p>系统会自动记录所有操作</p>
    </div>
    
    <div v-else class="logs-list">
      <div v-for="log in logs" :key="log.id" class="log-item">
        <div class="log-header">
          <div class="log-icon" :class="log.targetType">
            {{ getLogIcon(log.targetType) }}
          </div>
          <div class="log-info">
            <span class="log-action">{{ getActionLabel(log.action) }}</span>
            <span class="log-target" v-if="log.targetName">
              「{{ log.targetName }}」
            </span>
          </div>
        </div>
        <div class="log-body">
          <p class="log-details">{{ log.details }}</p>
          <div class="log-meta">
            <span class="log-operator">操作人: {{ log.operatorName || '系统' }}</span>
            <span class="log-time">{{ formatDate(log.timestamp) }}</span>
          </div>
        </div>
        <div v-if="log.before || log.after" class="log-changes">
          <details>
            <summary>查看变更详情</summary>
            <div class="changes-container">
              <div v-if="log.before" class="change-section">
                <h5>变更前</h5>
                <pre>{{ JSON.stringify(log.before, null, 2) }}</pre>
              </div>
              <div v-if="log.after" class="change-section">
                <h5>变更后</h5>
                <pre>{{ JSON.stringify(log.after, null, 2) }}</pre>
              </div>
            </div>
          </details>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue';
import { useAuthStore } from '@/stores/auth';
import { useTeamStore } from '@/stores/team';

const authStore = useAuthStore();
const teamStore = useTeamStore();

const currentUser = computed(() => authStore.currentUser);

const logs = ref([]);
const allUsers = ref([]);
const loading = ref(false);

const filters = reactive({
  action: '',
  targetType: '',
  operatorId: '',
  startTime: '',
  endTime: '',
});

onMounted(async () => {
  await loadAllUsers();
  await loadLogs();
});

const loadAllUsers = async () => {
  try {
    const result = await window.electronAPI.getAllUsers();
    if (result.success) {
      allUsers.value = result.users;
    }
  } catch (error) {
    console.error('加载用户列表失败:', error);
  }
};

const loadLogs = async () => {
  loading.value = true;
  try {
    const logFilters = {};
    
    if (filters.action) {
      logFilters.action = filters.action;
    }
    if (filters.targetType) {
      logFilters.targetType = filters.targetType;
    }
    if (filters.operatorId) {
      logFilters.operatorId = filters.operatorId === 'me' ? currentUser.value?.id : filters.operatorId;
    }
    if (filters.startTime) {
      logFilters.startTime = filters.startTime;
    }
    if (filters.endTime) {
      logFilters.endTime = filters.endTime;
    }
    
    const result = await window.electronAPI.getLogs(logFilters);
    if (result.success) {
      logs.value = result.logs;
    }
  } catch (error) {
    console.error('加载日志失败:', error);
  } finally {
    loading.value = false;
  }
};

const resetFilters = () => {
  filters.action = '';
  filters.targetType = '';
  filters.operatorId = '';
  filters.startTime = '';
  filters.endTime = '';
  loadLogs();
};

const getLogIcon = (targetType) => {
  const icons = {
    user: '👤',
    team: '👥',
    task: '📝',
  };
  return icons[targetType] || '📋';
};

const getActionLabel = (action) => {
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
};

const formatDate = (dateString) => {
  if (!dateString) return '';
  const date = new Date(dateString);
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  });
};

const exportLogs = async () => {
  const exportFilters = {};
  
  if (filters.action) {
    exportFilters.action = filters.action;
  }
  if (filters.targetType) {
    exportFilters.targetType = filters.targetType;
  }
  if (filters.operatorId) {
    exportFilters.operatorId = filters.operatorId === 'me' ? currentUser.value?.id : filters.operatorId;
  }
  if (filters.startTime) {
    exportFilters.startTime = filters.startTime;
  }
  if (filters.endTime) {
    exportFilters.endTime = filters.endTime;
  }
  
  const result = await window.electronAPI.exportLogsReport(exportFilters);
  
  if (result.success) {
    alert(`日志已导出到: ${result.filePath}`);
  } else if (result.message !== '用户取消导出') {
    alert(`导出失败: ${result.message}`);
  }
};
</script>

<style scoped>
.logs-page {
  max-width: 1000px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-header h2 {
  margin: 0;
  color: #1f2937;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  opacity: 0.9;
  transform: translateY(-1px);
}

.btn-secondary {
  background: #f3f4f6;
  color: #374151;
  border: 1px solid #d1d5db;
}

.btn-secondary:hover {
  background: #e5e7eb;
}

.filters {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  margin-bottom: 24px;
  padding: 16px;
  background: white;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  align-items: flex-end;
}

.filter-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.filter-item label {
  font-size: 13px;
  color: #6b7280;
}

.filter-select,
.filter-datetime {
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 14px;
  cursor: pointer;
  min-width: 140px;
}

.filter-actions {
  display: flex;
  gap: 8px;
  margin-left: auto;
}

.loading {
  text-align: center;
  padding: 40px;
  color: #6b7280;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 12px;
  border: 2px dashed #e5e7eb;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.empty-state h3 {
  margin: 0 0 8px 0;
  color: #374151;
}

.empty-state p {
  margin: 0;
  color: #6b7280;
}

.logs-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.log-item {
  background: white;
  border-radius: 12px;
  padding: 16px;
  border: 1px solid #e5e7eb;
  transition: all 0.2s;
}

.log-item:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  border-color: #d1d5db;
}

.log-header {
  display: flex;
  align-items: flex-start;
  gap: 12px;
}

.log-icon {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  flex-shrink: 0;
}

.log-icon.user {
  background: #dbeafe;
}

.log-icon.team {
  background: #fce7f3;
}

.log-icon.task {
  background: #d1fae5;
}

.log-info {
  flex: 1;
}

.log-action {
  font-weight: 600;
  color: #1f2937;
}

.log-target {
  color: #667eea;
  font-weight: 500;
}

.log-body {
  margin-left: 52px;
  margin-top: 8px;
}

.log-details {
  margin: 0 0 8px 0;
  color: #374151;
  font-size: 14px;
  line-height: 1.5;
}

.log-meta {
  display: flex;
  gap: 16px;
  font-size: 13px;
  color: #6b7280;
}

.log-operator,
.log-time {
  display: flex;
  align-items: center;
  gap: 4px;
}

.log-changes {
  margin-left: 52px;
  margin-top: 12px;
}

.log-changes details {
  background: #f9fafb;
  border-radius: 8px;
  padding: 8px 12px;
}

.log-changes summary {
  cursor: pointer;
  font-size: 13px;
  color: #667eea;
  font-weight: 500;
}

.changes-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-top: 12px;
}

.change-section {
  background: white;
  border-radius: 8px;
  padding: 12px;
  border: 1px solid #e5e7eb;
}

.change-section h5 {
  margin: 0 0 8px 0;
  font-size: 13px;
  color: #374151;
}

.change-section pre {
  margin: 0;
  font-size: 12px;
  color: #4b5563;
  overflow-x: auto;
  white-space: pre-wrap;
  word-break: break-all;
}
</style>
