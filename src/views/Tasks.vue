<template>
  <div class="tasks-page">
    <div class="page-header">
      <h2>任务管理</h2>
      <button 
        @click="showCreateModal = true" 
        class="btn btn-primary"
        :disabled="!currentTeam"
      >
        ➕ 创建任务
      </button>
    </div>
    
    <div v-if="!currentTeam" class="empty-state">
      <div class="empty-icon">📝</div>
      <h3>请先选择团队</h3>
      <p>请先在顶部选择或创建一个团队</p>
    </div>
    
    <div v-else-if="filteredTasks.length === 0" class="empty-state">
      <div class="empty-icon">📝</div>
      <h3>暂无任务</h3>
      <p>创建一个新任务开始吧！</p>
      <button @click="showCreateModal = true" class="btn btn-primary">
        创建任务
      </button>
    </div>
    
    <div v-else>
      <div class="filters">
        <div class="filter-item">
          <label>状态</label>
          <select v-model="filters.status" class="filter-select">
            <option value="">全部</option>
            <option v-for="s in taskStore.statusTypes" :key="s.value" :value="s.value">
              {{ s.label }}
            </option>
          </select>
        </div>
        <div class="filter-item">
          <label>优先级</label>
          <select v-model="filters.priority" class="filter-select">
            <option value="">全部</option>
            <option v-for="p in taskStore.priorityLevels" :key="p.value" :value="p.value">
              {{ p.label }}
            </option>
          </select>
        </div>
        <div class="filter-item">
          <label>指派人</label>
          <select v-model="filters.assigneeId" class="filter-select">
            <option value="">全部</option>
            <option value="me">指派给我</option>
            <option value="unassigned">未指派</option>
          </select>
        </div>
        <div class="filter-actions">
          <button @click="exportTasks" class="btn btn-secondary">
            📥 导出报表
          </button>
        </div>
      </div>
      
      <div class="tasks-grid">
        <div v-for="task in filteredTasks" :key="task.id" class="task-card">
          <div class="task-header">
            <h4>{{ task.title }}</h4>
            <div class="task-tags">
              <span 
                class="priority-tag"
                :style="{ background: getPriorityBg(task.priority), color: getPriorityColor(task.priority) }"
              >
                {{ taskStore.getPriorityLabel(task.priority) }}
              </span>
              <span 
                class="status-tag"
                :style="{ background: getStatusBg(task.status), color: getStatusColor(task.status) }"
              >
                {{ taskStore.getStatusLabel(task.status) }}
              </span>
            </div>
          </div>
          
          <div class="task-body">
            <p v-if="task.description" class="task-description">
              {{ task.description }}
            </p>
            <div class="task-meta">
              <div class="meta-item">
                <span class="meta-label">指派人:</span>
                <span class="meta-value">{{ getMemberName(task.assigneeId) || '未指派' }}</span>
              </div>
              <div class="meta-item">
                <span class="meta-label">创建人:</span>
                <span class="meta-value">{{ getMemberName(task.creatorId) }}</span>
              </div>
              <div class="meta-item" v-if="task.dueDate">
                <span class="meta-label">截止时间:</span>
                <span class="meta-value" :class="{ overdue: isOverdue(task) }">
                  {{ formatDate(task.dueDate) }}
                </span>
              </div>
            </div>
          </div>
          
          <div class="task-footer">
            <div class="status-selector">
              <label>更新状态:</label>
              <select 
                v-model="task.status" 
                @change="handleStatusChange(task)"
                class="status-select"
              >
                <option v-for="s in taskStore.statusTypes" :key="s.value" :value="s.value">
                  {{ s.label }}
                </option>
              </select>
            </div>
            <div class="task-actions">
              <button @click="editTask(task)" class="btn btn-secondary btn-sm">
                编辑
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div v-if="showCreateModal || showEditModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal">
        <div class="modal-header">
          <h3>{{ showCreateModal ? '创建新任务' : '编辑任务' }}</h3>
          <button @click="closeModal" class="btn-close">✕</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>任务标题 *</label>
            <input v-model="taskForm.title" type="text" placeholder="请输入任务标题" />
          </div>
          <div class="form-group">
            <label>任务描述</label>
            <textarea v-model="taskForm.description" placeholder="请输入任务描述（可选）" rows="4"></textarea>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>优先级</label>
              <select v-model="taskForm.priority" class="form-select">
                <option v-for="p in taskStore.priorityLevels" :key="p.value" :value="p.value">
                  {{ p.label }}
                </option>
              </select>
            </div>
            <div class="form-group">
              <label>状态</label>
              <select v-model="taskForm.status" class="form-select">
                <option v-for="s in taskStore.statusTypes" :key="s.value" :value="s.value">
                  {{ s.label }}
                </option>
              </select>
            </div>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>指派人</label>
              <select v-model="taskForm.assigneeId" class="form-select">
                <option value="">未指派</option>
                <option v-for="member in teamMembers" :key="member.userId" :value="member.userId">
                  {{ getMemberName(member.userId) }}
                </option>
              </select>
            </div>
            <div class="form-group">
              <label>截止时间</label>
              <input v-model="taskForm.dueDate" type="datetime-local" class="form-datetime" />
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button @click="closeModal" class="btn btn-secondary">取消</button>
          <button @click="saveTask" class="btn btn-primary" :disabled="!taskForm.title">
            {{ showCreateModal ? '创建' : '保存' }}
          </button>
        </div>
      </div>
    </div>
    
    <div v-if="message" class="message" :class="messageType">
      {{ message }}
    </div>
  </div>
</template>

<script setup>
import { ref, computed, reactive, onMounted, watch } from 'vue';
import { useAuthStore } from '@/stores/auth';
import { useTeamStore } from '@/stores/team';
import { useTaskStore } from '@/stores/task';

const authStore = useAuthStore();
const teamStore = useTeamStore();
const taskStore = useTaskStore();

const currentUser = computed(() => authStore.currentUser);
const currentTeam = computed(() => teamStore.currentTeam);

const showCreateModal = ref(false);
const showEditModal = ref(false);
const editingTask = ref(null);
const message = ref('');
const messageType = ref('success');

const filters = reactive({
  status: '',
  priority: '',
  assigneeId: '',
});

const taskForm = reactive({
  title: '',
  description: '',
  priority: 'medium',
  status: 'pending',
  assigneeId: '',
  dueDate: '',
});

const allUsers = ref([]);

onMounted(async () => {
  await taskStore.loadTasks();
  await loadAllUsers();
});

const teamMembers = computed(() => {
  if (!currentTeam.value) return [];
  return [
    { userId: currentTeam.value.ownerId },
    ...currentTeam.value.members,
  ];
});

const teamTasks = computed(() => taskStore.teamTasks);

const filteredTasks = computed(() => {
  let tasks = [...teamTasks.value];
  
  if (filters.status) {
    tasks = tasks.filter(t => t.status === filters.status);
  }
  
  if (filters.priority) {
    tasks = tasks.filter(t => t.priority === filters.priority);
  }
  
  if (filters.assigneeId === 'me') {
    tasks = tasks.filter(t => t.assigneeId === currentUser.value?.id);
  } else if (filters.assigneeId === 'unassigned') {
    tasks = tasks.filter(t => !t.assigneeId);
  } else if (filters.assigneeId) {
    tasks = tasks.filter(t => t.assigneeId === filters.assigneeId);
  }
  
  tasks.sort((a, b) => {
    const priorityOrder = { urgent: 0, high: 1, medium: 2, low: 3 };
    if (priorityOrder[a.priority] !== priorityOrder[b.priority]) {
      return priorityOrder[a.priority] - priorityOrder[b.priority];
    }
    return new Date(b.createdAt) - new Date(a.createdAt);
  });
  
  return tasks;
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

const getMemberName = (userId) => {
  if (!userId) return '';
  const user = allUsers.value.find(u => u.id === userId);
  return user ? (user.displayName || user.username) : '未知用户';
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
  });
};

const isOverdue = (task) => {
  if (!task.dueDate || task.status === 'completed') return false;
  return new Date(task.dueDate) < new Date();
};

const getPriorityBg = (priority) => {
  const colors = {
    low: '#f3f4f6',
    medium: '#dbeafe',
    high: '#fef3c7',
    urgent: '#fee2e2',
  };
  return colors[priority] || '#f3f4f6';
};

const getPriorityColor = (priority) => {
  const colors = {
    low: '#4b5563',
    medium: '#1d4ed8',
    high: '#92400e',
    urgent: '#dc2626',
  };
  return colors[priority] || '#4b5563';
};

const getStatusBg = (status) => {
  const colors = {
    pending: '#f3f4f6',
    in_progress: '#dbeafe',
    completed: '#d1fae5',
    rejected: '#fee2e2',
  };
  return colors[status] || '#f3f4f6';
};

const getStatusColor = (status) => {
  const colors = {
    pending: '#4b5563',
    in_progress: '#1d4ed8',
    completed: '#065f46',
    rejected: '#dc2626',
  };
  return colors[status] || '#4b5563';
};

const handleStatusChange = async (task) => {
  const result = await taskStore.updateTaskStatus(task.id, task.status, currentUser.value.id);
  if (result.success) {
    showMessage('状态更新成功！', 'success');
  } else {
    showMessage(result.message, 'error');
  }
};

const editTask = (task) => {
  editingTask.value = task;
  taskForm.title = task.title;
  taskForm.description = task.description || '';
  taskForm.priority = task.priority;
  taskForm.status = task.status;
  taskForm.assigneeId = task.assigneeId || '';
  taskForm.dueDate = task.dueDate ? new Date(task.dueDate).toISOString().slice(0, 16) : '';
  showEditModal.value = true;
};

const closeModal = () => {
  showCreateModal.value = false;
  showEditModal.value = false;
  editingTask.value = null;
  resetForm();
};

const resetForm = () => {
  taskForm.title = '';
  taskForm.description = '';
  taskForm.priority = 'medium';
  taskForm.status = 'pending';
  taskForm.assigneeId = '';
  taskForm.dueDate = '';
};

const saveTask = async () => {
  if (!taskForm.title.trim()) {
    showMessage('请输入任务标题', 'error');
    return;
  }
  
  const taskData = {
    title: taskForm.title.trim(),
    description: taskForm.description.trim(),
    priority: taskForm.priority,
    status: taskForm.status,
    assigneeId: taskForm.assigneeId || null,
    dueDate: taskForm.dueDate || null,
  };
  
  let result;
  if (showCreateModal.value) {
    result = await taskStore.createTask(taskData);
  } else if (editingTask.value) {
    result = await taskStore.updateTask(editingTask.value.id, taskData, currentUser.value.id);
  }
  
  if (result?.success) {
    showMessage(showCreateModal.value ? '任务创建成功！' : '任务更新成功！', 'success');
    closeModal();
  } else {
    showMessage(result?.message || '操作失败', 'error');
  }
};

const exportTasks = async () => {
  const result = await window.electronAPI.exportTasksReport(currentTeam.value?.id, {
    status: filters.status,
    priority: filters.priority,
  });
  
  if (result.success) {
    showMessage(`报表已导出到: ${result.filePath}`, 'success');
  } else if (result.message !== '用户取消导出') {
    showMessage(result.message, 'error');
  }
};

const showMessage = (msg, type = 'success') => {
  message.value = msg;
  messageType.value = type;
  setTimeout(() => {
    message.value = '';
  }, 3000);
};
</script>

<style scoped>
.tasks-page {
  max-width: 1400px;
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

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-secondary {
  background: #f3f4f6;
  color: #374151;
  border: 1px solid #d1d5db;
}

.btn-secondary:hover {
  background: #e5e7eb;
}

.btn-sm {
  padding: 6px 12px;
  font-size: 12px;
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
  margin: 0 0 20px 0;
  color: #6b7280;
}

.filters {
  display: flex;
  align-items: flex-end;
  gap: 16px;
  margin-bottom: 24px;
  padding: 16px;
  background: white;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  flex-wrap: wrap;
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
.status-select {
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 14px;
  cursor: pointer;
  min-width: 120px;
}

.filter-actions {
  margin-left: auto;
}

.tasks-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.task-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #e5e7eb;
  display: flex;
  flex-direction: column;
  transition: all 0.2s;
}

.task-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  border-color: #d1d5db;
}

.task-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 12px;
}

.task-header h4 {
  margin: 0;
  color: #1f2937;
  font-size: 16px;
  flex: 1;
}

.task-tags {
  display: flex;
  gap: 6px;
  flex-shrink: 0;
}

.priority-tag,
.status-tag {
  padding: 3px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.task-body {
  flex: 1;
  margin-bottom: 16px;
}

.task-description {
  margin: 0 0 12px 0;
  color: #6b7280;
  font-size: 14px;
  line-height: 1.5;
}

.task-meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 13px;
}

.meta-item {
  display: flex;
  gap: 4px;
}

.meta-label {
  color: #9ca3af;
}

.meta-value {
  color: #374151;
  font-weight: 500;
}

.meta-value.overdue {
  color: #dc2626;
}

.task-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 12px;
  border-top: 1px solid #f3f4f6;
}

.status-selector {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #6b7280;
}

.task-actions {
  display: flex;
  gap: 8px;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: white;
  border-radius: 12px;
  width: 100%;
  max-width: 600px;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #e5e7eb;
}

.modal-header h3 {
  margin: 0;
  color: #1f2937;
}

.btn-close {
  background: none;
  border: none;
  font-size: 20px;
  cursor: pointer;
  color: #6b7280;
  padding: 0;
  line-height: 1;
}

.btn-close:hover {
  color: #374151;
}

.modal-body {
  padding: 20px;
  overflow-y: auto;
  flex: 1;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  color: #374151;
  font-weight: 500;
  font-size: 14px;
}

.form-group input,
.form-group textarea,
.form-select,
.form-datetime {
  width: 100%;
  padding: 10px 14px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 14px;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.form-group input:focus,
.form-group textarea:focus,
.form-select:focus,
.form-datetime:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 20px;
  border-top: 1px solid #e5e7eb;
}

.message {
  position: fixed;
  top: 80px;
  right: 20px;
  padding: 12px 20px;
  border-radius: 8px;
  font-size: 14px;
  z-index: 1001;
  animation: slideIn 0.3s ease;
}

.message.success {
  background: #d1fae5;
  color: #065f46;
  border: 1px solid #6ee7b7;
}

.message.error {
  background: #fee2e2;
  color: #dc2626;
  border: 1px solid #fca5a5;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateX(100px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}
</style>
