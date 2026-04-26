<template>
  <el-container style="height: 100vh">
    <el-aside width="220px" style="background-color: #304156">
      <div class="logo">
        <h3>考勤打卡系统</h3>
      </div>
      <el-menu
        :default-active="activeMenu"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409EFF"
        router
      >
        <el-menu-item index="/dashboard">
          <el-icon><HomeFilled /></el-icon>
          <span>首页</span>
        </el-menu-item>
        
        <el-menu-item index="/attendance">
          <el-icon><Clock /></el-icon>
          <span>打卡</span>
        </el-menu-item>
        
        <el-menu-item index="/attendance-history">
          <el-icon><Document /></el-icon>
          <span>考勤历史</span>
        </el-menu-item>
        
        <el-menu-item index="/makeup-card">
          <el-icon><EditPen /></el-icon>
          <span>补卡申请</span>
        </el-menu-item>
        
        <el-menu-item index="/my-makeup-cards">
          <el-icon><List /></el-icon>
          <span>我的补卡</span>
        </el-menu-item>

        <el-sub-menu v-if="userStore.isApprover" index="approval">
          <template #title>
            <el-icon><DocumentChecked /></el-icon>
            <span>审批管理</span>
          </template>
          <el-menu-item index="/pending-approvals">待审批</el-menu-item>
        </el-sub-menu>

        <el-sub-menu v-if="userStore.isApprover" index="statistics">
          <template #title>
            <el-icon><DataLine /></el-icon>
            <span>考勤统计</span>
          </template>
          <el-menu-item index="/statistics-daily">每日统计</el-menu-item>
          <el-menu-item index="/statistics-monthly">月度统计</el-menu-item>
        </el-sub-menu>

        <el-sub-menu v-if="userStore.isAdmin" index="admin">
          <template #title>
            <el-icon><Setting /></el-icon>
            <span>系统管理</span>
          </template>
          <el-menu-item index="/locations">打卡地点</el-menu-item>
          <el-menu-item index="/rules">考勤规则</el-menu-item>
          <el-menu-item index="/users">用户管理</el-menu-item>
        </el-sub-menu>

        <el-menu-item index="/profile">
          <el-icon><UserFilled /></el-icon>
          <span>个人中心</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    
    <el-container>
      <el-header style="text-align: right; font-size: 12px; background: #fff; border-bottom: 1px solid #ddd">
        <div class="header-right">
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              <el-icon><User /></el-icon>
              {{ userStore.user?.name }} ({{ userStore.roleLabel }})
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <el-main style="background-color: #f5f7fa; overflow: auto">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)

const handleCommand = (command) => {
  if (command === 'logout') {
    userStore.logout()
    router.push('/login')
  } else if (command === 'profile') {
    router.push('/profile')
  }
}
</script>

<style scoped>
.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  border-bottom: 1px solid #3a4a5b;
}

.logo h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 500;
}

.header-right {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  height: 100%;
}

.user-info {
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 14px;
}
</style>
