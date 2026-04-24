<template>
  <div class="layout-container">
    <aside class="sidebar">
      <div class="sidebar-header">
        <h2>选课系统</h2>
        <p>学生端</p>
      </div>
      <nav class="sidebar-nav">
        <router-link 
          to="/student/courses" 
          class="nav-item"
          :class="{ active: $route.path === '/student/courses' }"
        >
          <span class="nav-icon">📚</span>
          <span>浏览课程</span>
        </router-link>
        <router-link 
          to="/student/my-courses" 
          class="nav-item"
          :class="{ active: $route.path === '/student/my-courses' }"
        >
          <span class="nav-icon">📋</span>
          <span>我的课程</span>
        </router-link>
      </nav>
    </aside>
    <main class="main-content">
      <header class="header">
        <div class="header-left">
          <h3>{{ currentPageTitle }}</h3>
          <div v-if="period" class="period-info">
            <span class="badge" :class="period.isActive ? 'badge-success' : 'badge-danger'">
              {{ period.isActive ? '选课中' : '选课已关闭' }}
            </span>
            <span class="period-text">
              选课周期: {{ period.startDate }} ~ {{ period.endDate }}
            </span>
          </div>
        </div>
        <div class="header-right">
          <span class="user-info">欢迎, {{ user.name }}</span>
          <button class="btn btn-default btn-small" @click="handleLogout">退出登录</button>
        </div>
      </header>
      <div class="content">
        <router-view />
      </div>
    </main>
  </div>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../store/user'
import { api } from '../utils/api'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const user = computed(() => userStore.user.value)
const period = ref(null)

const currentPageTitle = computed(() => {
  const titles = {
    '/student/courses': '浏览课程',
    '/student/my-courses': '我的课程'
  }
  return titles[route.path] || '选课系统'
})

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

const loadPeriod = async () => {
  try {
    const result = await api.getCurrentPeriod()
    if (result.success && result.period) {
      const today = new Date().toISOString().split('T')[0]
      period.value = {
        startDate: result.period.start_date,
        endDate: result.period.end_date,
        isActive: result.period.is_active && today >= result.period.start_date && today <= result.period.end_date
      }
    }
  } catch (error) {
    console.error('加载选课周期失败:', error)
  }
}

onMounted(() => {
  loadPeriod()
})
</script>

<style scoped>
.layout-container {
  display: flex;
  width: 100%;
  height: 100%;
}

.sidebar {
  width: 220px;
  background: linear-gradient(180deg, #304156 0%, #1a252f 100%);
  color: var(--white);
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  padding: 30px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.sidebar-header h2 {
  font-size: 20px;
  margin-bottom: 4px;
}

.sidebar-header p {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.6);
}

.sidebar-nav {
  padding: 20px 10px;
  flex: 1;
}

.nav-item {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  color: rgba(255, 255, 255, 0.7);
  text-decoration: none;
  border-radius: 4px;
  margin-bottom: 4px;
  transition: all 0.3s;
}

.nav-item:hover {
  background-color: rgba(255, 255, 255, 0.1);
  color: var(--white);
}

.nav-item.active {
  background-color: var(--primary-color);
  color: var(--white);
}

.nav-icon {
  margin-right: 10px;
  font-size: 18px;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 24px;
  background-color: var(--white);
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 20px;
}

.header-left h3 {
  font-size: 18px;
  color: var(--text-color);
}

.period-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.period-text {
  font-size: 12px;
  color: var(--text-secondary);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-info {
  font-size: 14px;
  color: var(--text-color);
}

.content {
  flex: 1;
  padding: 24px;
  overflow-y: auto;
  background-color: var(--bg-color);
}
</style>
