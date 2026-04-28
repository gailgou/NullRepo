<template>
  <div class="main-container">
    <div class="page-header">
      <h1 class="page-title">我的</h1>
    </div>
    
    <div class="card">
      <div style="display: flex; align-items: center; justify-content: space-between;">
        <div style="display: flex; align-items: center; gap: 16px;">
          <div style="width: 60px; height: 60px; border-radius: 50%; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); display: flex; align-items: center; justify-content: center; color: #fff; font-size: 24px; font-weight: bold;">
            匿
          </div>
          <div>
            <h3 style="font-size: 18px; color: #303133; margin-bottom: 4px;">匿名用户</h3>
            <p style="font-size: 13px; color: #909399;">ID: {{ shortAnonymousId }}</p>
          </div>
        </div>
        <el-tag v-if="userStore.isAdmin" type="danger">管理员</el-tag>
      </div>
    </div>
    
    <div class="card">
      <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; text-align: center;">
        <div @click="goRoute('my')" style="cursor: pointer;">
          <div style="font-size: 24px; font-weight: 600; color: #409eff;">{{ myStats.posts }}</div>
          <div style="font-size: 13px; color: #909399;">我的帖子</div>
        </div>
        <div @click="goRoute('favorites')" style="cursor: pointer;">
          <div style="font-size: 24px; font-weight: 600; color: #f56c6c;">{{ myStats.favorites }}</div>
          <div style="font-size: 13px; color: #909399;">我的收藏</div>
        </div>
        <div @click="goRoute('my')" style="cursor: pointer;">
          <div style="font-size: 24px; font-weight: 600; color: #e6a23c;">{{ myStats.pending }}</div>
          <div style="font-size: 13px; color: #909399;">待审核</div>
        </div>
      </div>
    </div>
    
    <div class="card" style="padding: 0;">
      <el-menu
        :default-active="activeMenu"
        mode="vertical"
        @select="handleMenuSelect"
        :collapse="false"
        style="border-right: none;"
      >
        <el-menu-item index="my-posts">
          <el-icon><Document /></el-icon>
          <span>我的帖子</span>
        </el-menu-item>
        <el-menu-item index="favorites">
          <el-icon><Star /></el-icon>
          <span>我的收藏</span>
        </el-menu-item>
        <el-menu-item index="reports">
          <el-icon><Warning /></el-icon>
          <span>我的举报</span>
        </el-menu-item>
        <el-menu-item index="admin" v-if="userStore.isAdmin">
          <el-icon><Setting /></el-icon>
          <span>管理后台</span>
        </el-menu-item>
        <el-menu-item index="admin-login" v-else>
          <el-icon><User /></el-icon>
          <span>管理员登录</span>
        </el-menu-item>
        <el-menu-item index="logout">
          <el-icon><SwitchButton /></el-icon>
          <span>退出登录</span>
        </el-menu-item>
      </el-menu>
    </div>
    
    <div v-loading="loading" style="margin-top: 20px;">
      <h3 style="margin-bottom: 16px; font-size: 16px; color: #303133;">{{ currentSectionTitle }}</h3>
      
      <div v-if="currentSection === 'my-posts'">
        <div v-if="myPosts.length === 0" class="empty-container" style="min-height: 150px;">
          <p style="color: #909399;">暂无帖子</p>
          <el-button type="primary" @click="goPublish" style="margin-top: 12px;">
            发布第一篇
          </el-button>
        </div>
        
        <div
          v-for="post in myPosts"
          :key="post.id"
          class="card"
          @click="goPostDetail(post.id)"
        >
          <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
            <span
              class="emotion-tag"
              :style="{ backgroundColor: getCategoryColor(post.emotion_category) }"
            >
              {{ getCategoryName(post.emotion_category) }}
            </span>
            <span class="post-status-badge" :class="post.status">
              {{ getStatusText(post.status) }}
            </span>
          </div>
          <div class="post-content">{{ truncateContent(post.content) }}</div>
          <div class="post-meta">
            <span>{{ formatTime(post.created_at) }}</span>
          </div>
        </div>
      </div>
      
      <div v-if="currentSection === 'reports'">
        <div v-if="myReports.length === 0" class="empty-container" style="min-height: 150px;">
          <p style="color: #909399;">暂无举报记录</p>
        </div>
        
        <div
          v-for="report in myReports"
          :key="report.id"
          class="card"
        >
          <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
            <span class="report-reason-tag">{{ getReportReasonText(report.reason) }}</span>
            <span class="status-tag" :class="report.status">
              {{ getReportStatusText(report.status) }}
            </span>
          </div>
          <div v-if="report.post" style="color: #606266; font-size: 13px; margin-bottom: 8px;">
            举报内容: {{ report.post.content?.substring(0, 50) }}...
          </div>
          <div style="color: #909399; font-size: 12px;">
            {{ formatTime(report.created_at) }}
          </div>
        </div>
      </div>
    </div>
    
    <div style="height: 80px;"></div>
    
    <div class="bottom-nav">
      <div
        class="nav-item"
        @click="goRoute('home')"
      >
        <el-icon><HomeFilled /></el-icon>
        <span>首页</span>
      </div>
      <div
        class="nav-item"
        @click="goPublish"
      >
        <el-icon><CirclePlusFilled /></el-icon>
        <span>发布</span>
      </div>
      <div
        class="nav-item"
        :class="{ active: currentRoute === 'my' }"
      >
        <el-icon><UserFilled /></el-icon>
        <span>我的</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { getPosts } from '@/api/posts'
import { getMyReports } from '@/api/reports'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const loading = ref(false)
const myPosts = ref([])
const myReports = ref([])
const currentSection = ref('my-posts')

const activeMenu = computed(() => currentSection.value)

const shortAnonymousId = computed(() => {
  const id = userStore.anonymousId
  return id ? `${id.substring(0, 8)}...` : ''
})

const currentSectionTitle = computed(() => {
  const titles = {
    'my-posts': '我的帖子',
    'favorites': '我的收藏',
    'reports': '我的举报'
  }
  return titles[currentSection.value] || '我的帖子'
})

const myStats = computed(() => {
  const approved = myPosts.value.filter(p => p.status === 'approved').length
  const pending = myPosts.value.filter(p => p.status === 'pending').length
  return {
    posts: approved,
    favorites: 0,
    pending
  }
})

const categories = computed(() => userStore.categories)

const getCategoryName = (id) => {
  const cat = categories.value.find(c => c.id === id)
  return cat ? cat.name : id
}

const getCategoryColor = (id) => {
  const cat = categories.value.find(c => c.id === id)
  return cat ? cat.color : '#808080'
}

const getStatusText = (status) => {
  const map = {
    pending: '待审核',
    approved: '已通过',
    rejected: '已拒绝'
  }
  return map[status] || status
}

const getReportReasonText = (reason) => {
  const map = {
    spam: '垃圾广告',
    violence: '暴力内容',
    hate_speech: '仇恨言论',
    explicit_content: '色情内容',
    other: '其他'
  }
  return map[reason] || reason
}

const getReportStatusText = (status) => {
  const map = {
    pending: '待处理',
    handled: '已处理',
    dismissed: '已驳回'
  }
  return map[status] || status
}

const truncateContent = (content) => {
  if (content.length > 100) {
    return content.substring(0, 100) + '...'
  }
  return content
}

const formatTime = (timeStr) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  return date.toLocaleDateString('zh-CN') + ' ' + date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

const handleMenuSelect = async (index) => {
  if (index === 'logout') {
    try {
      await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      })
      userStore.logout()
      ElMessage.success('已退出登录')
      router.push('/home')
    } catch (error) {
      if (error !== 'cancel') {
        console.error('退出登录失败:', error)
      }
    }
  } else if (index === 'admin') {
    router.push('/admin')
  } else if (index === 'admin-login') {
    router.push('/admin/login')
  } else if (index === 'favorites') {
    router.push('/favorites')
  } else {
    currentSection.value = index
    fetchCurrentSection()
  }
}

const fetchCurrentSection = async () => {
  loading.value = true
  try {
    if (currentSection.value === 'my-posts') {
      const res = await getPosts({ user_only: true })
      myPosts.value = res.data.posts
    } else if (currentSection.value === 'reports') {
      const res = await getMyReports()
      myReports.value = res.data.reports
    }
  } catch (error) {
    console.error('获取数据失败:', error)
  } finally {
    loading.value = false
  }
}

const goRoute = (routeName) => {
  if (routeName === 'favorites') {
    router.push('/favorites')
  } else {
    router.push({ name: routeName.charAt(0).toUpperCase() + routeName.slice(1) })
  }
}

const goPublish = () => {
  router.push('/publish')
}

const goPostDetail = (id) => {
  router.push(`/post/${id}`)
}

const currentRoute = computed(() => {
  return route.name?.toLowerCase() || 'my'
})

onMounted(() => {
  fetchCurrentSection()
})
</script>

<script>
import {
  HomeFilled,
  CirclePlusFilled,
  UserFilled,
  Document,
  Star,
  Warning,
  Setting,
  User,
  SwitchButton
} from '@element-plus/icons-vue'

export default {
  components: {
    HomeFilled,
    CirclePlusFilled,
    UserFilled,
    Document,
    Star,
    Warning,
    Setting,
    User,
    SwitchButton
  }
}
</script>
