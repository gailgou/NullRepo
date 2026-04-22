import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import { useAuthStore } from './auth';

export const useTeamStore = defineStore('team', () => {
  const authStore = useAuthStore();
  const teams = ref([]);
  const currentTeam = ref(null);

  const userTeams = computed(() => {
    if (!authStore.currentUser) return [];
    return teams.value.filter(team => 
      team.ownerId === authStore.currentUser.id ||
      team.members.some(m => m.userId === authStore.currentUser.id)
    );
  });

  async function loadTeams() {
    try {
      const result = await window.electronAPI.getTeams();
      if (result.success) {
        teams.value = result.teams;
      }
    } catch (error) {
      console.error('加载团队失败:', error);
    }
  }

  async function createTeam(name, description) {
    try {
      const result = await window.electronAPI.createTeam(name, description, authStore.currentUser.id);
      if (result.success) {
        teams.value.push(result.team);
        return { success: true };
      } else {
        return { success: false, message: result.message };
      }
    } catch (error) {
      return { success: false, message: error.message };
    }
  }

  async function addMember(teamId, userId, role) {
    try {
      const result = await window.electronAPI.addTeamMember(teamId, userId, role, authStore.currentUser.id);
      if (result.success) {
        const teamIndex = teams.value.findIndex(t => t.id === teamId);
        if (teamIndex !== -1) {
          teams.value[teamIndex] = JSON.parse(JSON.stringify(result.team));
        }
        if (currentTeam.value?.id === teamId) {
          currentTeam.value = JSON.parse(JSON.stringify(result.team));
        }
        return { success: true, team: result.team };
      } else {
        return { success: false, message: result.message };
      }
    } catch (error) {
      return { success: false, message: error.message };
    }
  }

  async function updateMemberRole(teamId, userId, role) {
    try {
      const result = await window.electronAPI.updateMemberRole(teamId, userId, role, authStore.currentUser.id);
      if (result.success) {
        const teamIndex = teams.value.findIndex(t => t.id === teamId);
        if (teamIndex !== -1) {
          teams.value[teamIndex] = JSON.parse(JSON.stringify(result.team));
        }
        if (currentTeam.value?.id === teamId) {
          currentTeam.value = JSON.parse(JSON.stringify(result.team));
        }
        return { success: true, team: result.team };
      } else {
        return { success: false, message: result.message };
      }
    } catch (error) {
      return { success: false, message: error.message };
    }
  }

  async function removeMember(teamId, userId) {
    try {
      const result = await window.electronAPI.removeTeamMember(teamId, userId, authStore.currentUser.id);
      if (result.success) {
        const teamIndex = teams.value.findIndex(t => t.id === teamId);
        if (teamIndex !== -1) {
          teams.value[teamIndex] = JSON.parse(JSON.stringify(result.team));
        }
        if (currentTeam.value?.id === teamId) {
          currentTeam.value = JSON.parse(JSON.stringify(result.team));
        }
        return { success: true, team: result.team };
      } else {
        return { success: false, message: result.message };
      }
    } catch (error) {
      return { success: false, message: error.message };
    }
  }

  function getUserRole(teamId, userId) {
    const team = teams.value.find(t => t.id === teamId);
    if (!team) return null;
    
    if (team.ownerId === userId) return 'owner';
    
    const member = team.members.find(m => m.userId === userId);
    return member ? member.role : null;
  }

  function hasPermission(teamId, userId, permission) {
    const role = getUserRole(teamId, userId);
    if (!role) return false;

    const permissions = {
      owner: ['read', 'write', 'admin', 'delete'],
      admin: ['read', 'write', 'admin'],
      member: ['read', 'write'],
      viewer: ['read'],
    };

    return permissions[role]?.includes(permission) || false;
  }

  return {
    teams,
    currentTeam,
    userTeams,
    loadTeams,
    createTeam,
    addMember,
    updateMemberRole,
    removeMember,
    getUserRole,
    hasPermission,
  };
});
