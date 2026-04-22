<template>
  <div class="dashboard">
    <header class="header">
      <div class="header-left">
        <h1 class="logo">📋 任务协作管理系统</h1>
      </div>
      <div class="header-center">
        <select v-if="currentTeam" v-model="selectedTeamId" @change="switchTeam" class="team-selector">
          <option :value="team.id" v-for="team in userTeams" :key="team.id">
            {{ team.name }}
          </option>
        </select>
        <span v-else class="no-team">请先创建或加入团队</span>
      </div>
      <div class="header-right">
        <span class="user-info">{{ currentUser?.displayName }}</span>
        <button @click="handleLogout" class="btn-logout">退出登录</button>
      </div>
    </header>
    
    <div class="main-content">
      <aside class="sidebar">
        <nav class="nav-menu">
          <router-link 
            to="/teams" 
            class="nav-item"
            :class="{ active: $route.path === '/teams' }"
          >
            <span class="nav-icon">👥</span>
            <span>团队管理</span>
          </router-link>
          <router-link 
            to="/tasks" 
            class="nav-item"
            :class="{ active: $route.path === '/tasks' }"
          >
            <span class="nav-icon">📝</span>
            <span>任务管理</span>
          </router-link>
          <router-link 
            to="/logs" 
            class="nav-item"
            :class="{ active: $route.path === '/logs' }"
          >
            <span class="nav-icon">📊</span>
            <span>操作日志</span>
          </router-link>
        </nav>
      </aside>
      
      <main class="content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { useTeamStore } from '@/stores/team';

const router = useRouter();
const authStore = useAuthStore();
const teamStore = useTeamStore();

const currentUser = computed(() => authStore.currentUser);
const userTeams = computed(() => teamStore.userTeams);
const currentTeam = computed(() => teamStore.currentTeam);

const selectedTeamId = ref(null);

onMounted(() => {
  authStore.checkAuth();
  if (!authStore.isLoggedIn) {
    router.push('/login');
    return;
  }
  teamStore.loadTeams();
});

watch(userTeams, (teams) => {
  if (teams.length > 0) {
    if (!teamStore.currentTeam) {
      teamStore.currentTeam = teams[0];
      selectedTeamId.value = teams[0].id;
    } else {
      selectedTeamId.value = teamStore.currentTeam.id;
    }
  }
}, { immediate: true });

const switchTeam = () => {
  const team = userTeams.value.find(t => t.id === selectedTeamId.value);
  if (team) {
    teamStore.currentTeam = team;
  }
};

const handleLogout = () => {
  authStore.logout();
  router.push('/login');
};
</script>

<style scoped>
.dashboard {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  height: 60px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  color: white;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.header-left .logo {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
}

.header-center {
  flex: 1;
  display: flex;
  justify-content: center;
}

.team-selector {
  padding: 8px 16px;
  border-radius: 8px;
  border: none;
  background: rgba(255, 255, 255, 0.2);
  color: white;
  font-size: 14px;
  cursor: pointer;
  min-width: 200px;
}

.team-selector option {
  color: #333;
}

.team-selector:focus {
  outline: none;
  background: rgba(255, 255, 255, 0.3);
}

.no-team {
  font-size: 14px;
  opacity: 0.8;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-info {
  font-size: 14px;
}

.btn-logout {
  padding: 8px 16px;
  border: 1px solid rgba(255, 255, 255, 0.3);
  background: transparent;
  color: white;
  border-radius: 6px;
  font-size: 14px;
  cursor: pointer;
  transition: background-color 0.2s;
}

.btn-logout:hover {
  background: rgba(255, 255, 255, 0.1);
}

.main-content {
  flex: 1;
  display: flex;
}

.sidebar {
  width: 220px;
  background: #fff;
  border-right: 1px solid #e5e7eb;
  padding: 20px 0;
}

.nav-menu {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 20px;
  color: #374151;
  text-decoration: none;
  font-size: 14px;
  transition: all 0.2s;
}

.nav-item:hover {
  background: #f3f4f6;
  color: #667eea;
}

.nav-item.active {
  background: linear-gradient(90deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
  color: #667eea;
  border-right: 3px solid #667eea;
  font-weight: 500;
}

.nav-icon {
  font-size: 18px;
}

.content {
  flex: 1;
  padding: 24px;
  background: #f9fafb;
  overflow-y: auto;
}
</style>
