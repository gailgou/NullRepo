import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import { useAuthStore } from './auth';
import { useTeamStore } from './team';

export const useLogStore = defineStore('log', () => {
  const authStore = useAuthStore();
  const teamStore = useTeamStore();
  const logs = ref([]);

  async function loadLogs() {
    try {
      const result = await window.electronAPI.getLogs();
      if (result.success) {
        logs.value = result.logs;
      }
    } catch (error) {
      console.error('加载日志失败:', error);
    }
  }

  async function getLogsByFilter(filters) {
    try {
      const result = await window.electronAPI.getLogs(filters);
      if (result.success) {
        return result.logs;
      }
      return [];
    } catch (error) {
      console.error('获取日志失败:', error);
      return [];
    }
  }

  async function exportTasksReport(teamId, filters) {
    try {
      const result = await window.electronAPI.exportTasksReport(teamId, filters);
      if (result.success) {
        return { success: true, filePath: result.filePath };
      } else {
        return { success: false, message: result.message };
      }
    } catch (error) {
      return { success: false, message: error.message };
    }
  }

  async function exportLogsReport(filters) {
    try {
      const result = await window.electronAPI.exportLogsReport(filters);
      if (result.success) {
        return { success: true, filePath: result.filePath };
      } else {
        return { success: false, message: result.message };
      }
    } catch (error) {
      return { success: false, message: error.message };
    }
  }

  const teamLogs = computed(() => {
    if (!teamStore.currentTeam) return [];
    return logs.value.filter(log => log.teamId === teamStore.currentTeam.id);
  });

  const myLogs = computed(() => {
    if (!authStore.currentUser) return [];
    return teamLogs.value.filter(log => log.operatorId === authStore.currentUser.id);
  });

  return {
    logs,
    loadLogs,
    getLogsByFilter,
    exportTasksReport,
    exportLogsReport,
    teamLogs,
    myLogs,
  };
});
