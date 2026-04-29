<template>
  <div class="layout-container">
    <el-header class="layout-header">
      <div class="header-content">
        <div class="logo" @click="goHome">
          <el-icon size="32" color="#409eff"><Promotion /></el-icon>
          <span class="logo-text">公益志愿平台</span>
        </div>
        <div class="nav-menu">
          <el-menu 
            :default-active="activeMenu" 
            mode="horizontal" 
            router
            background-color="transparent"
            text-color="#303133"
            active-text-color="#409eff"
          >
            <el-menu-item index="/home">首页</el-menu-item>
            <el-menu-item index="/activities">公益活动</el-menu-item>
            <el-menu-item index="/organizations">公益组织</el-menu-item>
            <el-menu-item index="/donations">公益捐赠</el-menu-item>
            <el-menu-item index="/needs">帮扶需求</el-menu-item>
            <el-menu-item index="/announcements">公示公开</el-menu-item>
          </el-menu>
        </div>
        <div class="user-area">
          <template v-if="userStore.isLoggedIn">
            <el-dropdown trigger="click" @command="handleCommand">
              <div class="user-info">
                <el-avatar :size="36" class="user-avatar">
                  <span v-if="userStore.user?.realName">{{ userStore.user.realName.charAt(0) }}</span>
                  <span v-else-if="userStore.user?.username">{{ userStore.user.username.charAt(0) }}</span>
                </el-avatar>
                <span class="user-name">{{ userStore.user?.realName || userStore.user?.username }}</span>
                <el-tag v-if="userStore.isAdmin" type="danger" size="small">管理员</el-tag>
                <el-tag v-else-if="userStore.isVolunteer" type="primary" size="small">志愿者</el-tag>
                <el-tag v-else-if="userStore.isOrganization" type="success" size="small">组织</el-tag>
              </div>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">
                    <el-icon><User /></el-icon> 个人中心
                  </el-dropdown-item>
                  <el-dropdown-item v-if="userStore.isAdmin" command="admin/dashboard">
                    <el-icon><Setting /></el-icon> 管理后台
                  </el-dropdown-item>
                  <el-dropdown-item v-if="userStore.isOrganization" command="org/dashboard">
                    <el-icon><OfficeBuilding /></el-icon> 组织管理
                  </el-dropdown-item>
                  <el-dropdown-item v-if="userStore.isVolunteer" command="my-activities">
                    <el-icon><Calendar /></el-icon> 我的活动
                  </el-dropdown-item>
                  <el-dropdown-item v-if="userStore.isVolunteer" command="my-donations">
                    <el-icon><Wallet /></el-icon> 我的捐赠
                  </el-dropdown-item>
                  <el-dropdown-item v-if="userStore.isVolunteer" command="my-needs">
                    <el-icon><HelpFilled /></el-icon> 我的需求
                  </el-dropdown-item>
                  <el-dropdown-item divided command="logout">
                    <el-icon><SwitchButton /></el-icon> 退出登录
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
          <template v-else>
            <el-button type="primary" @click="goLogin">登录</el-button>
            <el-button @click="goRegister">注册</el-button>
          </template>
        </div>
      </div>
    </el-header>
    <main class="layout-main">
      <router-view />
    </main>
    <el-footer class="layout-footer">
      <div class="footer-content">
        <p>© 2024 公益志愿平台 版权所有</p>
        <p class="footer-links">
          <span>关于我们</span>
          <span>联系我们</span>
          <span>使用条款</span>
          <span>隐私政策</span>
        </p>
      </div>
    </el-footer>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Promotion, 
  User, 
  Setting, 
  OfficeBuilding,
  Calendar,
  Wallet,
  HelpFilled,
  SwitchButton
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)

const goHome = () => router.push('/home')
const goLogin = () => router.push('/login')
const goRegister = () => router.push('/register')

const handleCommand = async (command) => {
  console.log('[Layout] handleCommand called with:', command)
  
  if (command === 'logout') {
    try {
      await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      })
      userStore.logout()
      ElMessage.success('已退出登录')
      console.log('[Layout] Logout complete, navigating to home')
      router.push('/home')
    } catch {
    }
  } else {
    const targetPath = `/${command}`
    console.log('[Layout] Navigating to:', targetPath)
    try {
      await router.push(targetPath)
      console.log('[Layout] Navigation successful')
    } catch (error) {
      console.error('[Layout] Navigation failed:', error)
      ElMessage.error('页面跳转失败')
    }
  }
}
</script>

<style scoped>
.layout-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.layout-header {
  height: 64px;
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  position: sticky;
  top: 0;
  z-index: 100;
  padding: 0;
}

.header-content {
  max-width: 1400px;
  margin: 0 auto;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
}

.logo {
  display: flex;
  align-items: center;
  cursor: pointer;
}

.logo-text {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-left: 10px;
}

.nav-menu {
  flex: 1;
  display: flex;
  justify-content: center;
}

.nav-menu :deep(.el-menu) {
  border-bottom: none;
}

.user-area {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 6px;
  transition: background 0.3s;
}

.user-info:hover {
  background: #f5f7fa;
}

.user-name {
  font-size: 14px;
  color: #303133;
  max-width: 80px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  font-weight: 600;
}

.layout-main {
  flex: 1;
  background: #f5f7fa;
}

.layout-footer {
  height: 100px;
  background: #303133;
  color: #909399;
  padding: 0;
}

.footer-content {
  max-width: 1400px;
  margin: 0 auto;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.footer-content p {
  margin: 5px 0;
  font-size: 13px;
}

.footer-links {
  display: flex;
  gap: 20px;
}

.footer-links span {
  cursor: pointer;
  transition: color 0.3s;
}

.footer-links span:hover {
  color: #409eff;
}
</style>
