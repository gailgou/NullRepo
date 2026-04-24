<template>
  <div class="layout-container">
    <aside class="sidebar">
      <div class="sidebar-header">
        <h2>选课系统</h2>
        <p>教师端</p>
      </div>
      <nav class="sidebar-nav">
        <router-link 
          to="/teacher/courses" 
          class="nav-item"
          :class="{ active: $route.path === '/teacher/courses' }"
        >
          <span class="nav-icon">📖</span>
          <span>课程管理</span>
        </router-link>
        <router-link 
          to="/teacher/period" 
          class="nav-item"
          :class="{ active: $route.path === '/teacher/period' }"
        >
          <span class="nav-icon">📅</span>
          <span>选课周期</span>
        </router-link>
      </nav>
    </aside>
    <main class="main-content">
      <header class="header">
        <div class="header-left">
          <h3>{{ currentPageTitle }}</h3>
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
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../store/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const user = computed(() => userStore.user.value)

const currentPageTitle = computed(() => {
  const titles = {
    '/teacher/courses': '课程管理',
    '/teacher/period': '选课周期'
  }
  return titles[route.path] || '选课系统'
})

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout-container {
  display: flex;
  width: 100%;
  height: 100%;
}

.sidebar {
  width: 220px;
  background: linear-gradient(180deg, #2d8cf0 0%, #1c5aa6 100%);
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
  background-color: rgba(255, 255, 255, 0.2);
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

.header-left h3 {
  font-size: 18px;
  color: var(--text-color);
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
