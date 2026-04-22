import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import { useAuthStore } from './auth';
import { useTeamStore } from './team';

export const useTaskStore = defineStore('task', () => {
  const authStore = useAuthStore();
  const teamStore = useTeamStore();
  const tasks = ref([]);

  const priorityLevels = [
    { value: 'low', label: '低', color: '#6c757d' },
    { value: 'medium', label: '中', color: '#007bff' },
    { value: 'high', label: '高', color: '#ffc107' },
    { value: 'urgent', label: '紧急', color: '#dc3545' },
  ];

  const statusTypes = [
    { value: 'pending', label: '待处理', color: '#6c757d' },
    { value: 'in_progress', label: '进行中', color: '#007bff' },
    { value: 'completed', label: '已完成', color: '#28a745' },
    { value: 'rejected', label: '已驳回', color: '#dc3545' },
  ];

  const teamTasks = computed(() => {
    if (!teamStore.currentTeam) return [];
    return tasks.value.filter(t => t.teamId === teamStore.currentTeam.id);
  });

  const myTasks = computed(() => {
    if (!authStore.currentUser) return [];
    return teamTasks.value.filter(t => 
      t.assigneeId === authStore.currentUser.id || 
      t.creatorId === authStore.currentUser.id
    );
  });

  async function loadTasks() {
    try {
      const result = await window.electronAPI.getTasks();
      if (result.success) {
        tasks.value = result.tasks;
      }
    } catch (error) {
      console.error('加载任务失败:', error);
    }
  }

  async function createTask(taskData) {
    try {
      const data = {
        ...taskData,
        teamId: teamStore.currentTeam.id,
        creatorId: authStore.currentUser.id,
      };
      const result = await window.electronAPI.createTask(data, authStore.currentUser.id);
      if (result.success) {
        tasks.value.push(result.task);
        return { success: true };
      } else {
        return { success: false, message: result.message };
      }
    } catch (error) {
      return { success: false, message: error.message };
    }
  }

  async function updateTask(taskId, updates) {
    try {
      const result = await window.electronAPI.updateTask(taskId, updates, authStore.currentUser.id);
      if (result.success) {
        const index = tasks.value.findIndex(t => t.id === taskId);
        if (index !== -1) {
          tasks.value[index] = result.task;
        }
        return { success: true };
      } else {
        return { success: false, message: result.message };
      }
    } catch (error) {
      return { success: false, message: error.message };
    }
  }

  async function updateTaskStatus(taskId, status) {
    return updateTask(taskId, { status });
  }

  async function assignTask(taskId, assigneeId) {
    return updateTask(taskId, { assigneeId });
  }

  function getPriorityLabel(priority) {
    const p = priorityLevels.find(p => p.value === priority);
    return p ? p.label : priority;
  }

  function getStatusLabel(status) {
    const s = statusTypes.find(s => s.value === status);
    return s ? s.label : status;
  }

  function getPriorityColor(priority) {
    const p = priorityLevels.find(p => p.value === priority);
    return p ? p.color : '#6c757d';
  }

  function getStatusColor(status) {
    const s = statusTypes.find(s => s.value === status);
    return s ? s.color : '#6c757d';
  }

  return {
    tasks,
    priorityLevels,
    statusTypes,
    teamTasks,
    myTasks,
    loadTasks,
    createTask,
    updateTask,
    updateTaskStatus,
    assignTask,
    getPriorityLabel,
    getStatusLabel,
    getPriorityColor,
    getStatusColor,
  };
});
