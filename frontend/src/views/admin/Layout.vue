<template>
  <div class="admin-layout">
    <div class="admin-sidebar">
      <div class="admin-sidebar-title">
        <el-icon style="margin-right: 8px;"><Setting /></el-icon>
        管理后台
      </div>
      
      <div
        v-for="item in menuItems"
        :key="item.path"
        class="admin-menu-item"
        :class="{ active: isActiveMenu(item.path) }"
        @click="goTo(item.path)"
      >
        <el-icon><component :is="item.icon" /></el-icon>
        <span>{{ item.label }}</span>
      </div>
      
      <div style="margin-top: auto; padding-top: 20px; border-top: 1px solid #3a4a5e;">
        <div class="admin-menu-item" @click="logout">
          <el-icon><SwitchButton /></el-icon>
          <span>退出登录</span>
        </div>
        <div class="admin-menu-item" @click="goHome">
          <el-icon><HomeFilled /></el-icon>
          <span>返回首页</span>
        </div>
      </div>
    </div>
    
    <div class="admin-main">
      <div class="admin-header">
        <div style="font-size: 16px; font-weight: 500; color: #303133;">
          {{ currentPageTitle }}
        </div>
        <div style="display: flex; align-items: center; gap: 16px;">
          <el-tag type="danger">管理员</el-tag>
          <span style="color: #909399; font-size: 13px;">
            ID: {{ shortAnonymousId }}
          </span>
        </div>
      </div>
      
      <div class="admin-content">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Setting,
  DataAnalysis,
  DocumentChecked,
  Warning,
  List,
  SwitchButton,
  HomeFilled
} from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const menuItems = [
  { path: '/admin/dashboard', label: '仪表盘', icon: 'DataAnalysis' },
  { path: '/admin/review', label: '内容审核', icon: 'DocumentChecked' },
  { path: '/admin/reports', label: '举报管理', icon: 'Warning' },
  { path: '/admin/posts', label: '帖子管理', icon: 'List' }
]

const shortAnonymousId = computed(() => {
  const id = userStore.anonymousId
  return id ? `${id.substring(0, 8)}...` : ''
})

const currentPageTitle = computed(() => {
  const item = menuItems.find(m => m.path === route.path)
  return item ? item.label : '管理后台'
})

const isActiveMenu = (path) => {
  return route.path === path || route.path.startsWith(path + '/')
}

const goTo = (path) => {
  router.push(path)
}

const goHome = () => {
  router.push('/home')
}

const logout = () => {
  userStore.logout()
  ElMessage.success('已退出登录')
  router.push('/admin/login')
}
</script>
