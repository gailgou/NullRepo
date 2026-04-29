<template>
  <div class="activity-detail-page">
    <div class="page-container" v-loading="loading">
      <div class="page-header" v-if="activity">
        <el-breadcrumb separator="/" style="margin-bottom: 20px;">
          <el-breadcrumb-item :to="{ path: '/home' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/activities' }">公益活动</el-breadcrumb-item>
          <el-breadcrumb-item>{{ activity.title }}</el-breadcrumb-item>
        </el-breadcrumb>
        
        <div class="activity-header">
          <div class="activity-info">
            <el-tag :type="getStatusType(activity.status)" size="large" style="margin-bottom: 15px;">
              {{ getStatusText(activity.status) }}
            </el-tag>
            <h1 class="activity-title">{{ activity.title }}</h1>
            <div class="activity-meta">
              <span class="meta-item">
                <el-icon><Calendar /></el-icon>
                {{ formatDate(activity.startDate) }} 至 {{ formatDate(activity.endDate) }}
              </span>
              <span class="meta-item">
                <el-icon><Location /></el-icon>
                {{ activity.location }}
              </span>
              <span class="meta-item">
                <el-icon><User /></el-icon>
                {{ activity.currentParticipants }}/{{ activity.maxParticipants }} 人
              </span>
            </div>
          </div>
          <div class="activity-action" v-if="userStore.isLoggedIn && userStore.role === 'volunteer'">
            <el-button 
              type="primary" 
              size="large" 
              :disabled="activity.status !== 'recruiting'"
              @click="handleRegister"
            >
              立即报名
            </el-button>
          </div>
        </div>
      </div>

      <div class="content-grid" v-if="activity">
        <div class="main-content">
          <el-card class="section-card">
            <template #header>
              <h3 class="section-title">活动介绍</h3>
            </template>
            <div class="content-text">
              {{ activity.description }}
            </div>
          </el-card>

          <el-card class="section-card" style="margin-top: 20px;">
            <template #header>
              <h3 class="section-title">活动要求</h3>
            </template>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="活动类别">{{ activity.category }}</el-descriptions-item>
              <el-descriptions-item label="招募人数">{{ activity.maxParticipants }} 人</el-descriptions-item>
              <el-descriptions-item label="报名截止">{{ formatDate(activity.startDate) }}</el-descriptions-item>
              <el-descriptions-item label="服务时长">约 {{ activity.estimatedHours || 4 }} 小时</el-descriptions-item>
            </el-descriptions>
          </el-card>
        </div>

        <div class="sidebar">
          <el-card class="sidebar-card">
            <template #header>
              <h4>发布组织</h4>
            </template>
            <div class="org-info" v-if="organization" @click="goOrgDetail(organization._id)">
              <el-avatar :size="56" class="org-avatar">
                {{ organization.name?.charAt(0) || '组' }}
              </el-avatar>
              <div class="org-detail">
                <h4 class="org-name">{{ organization.name }}</h4>
                <p class="org-desc">{{ truncate(organization.description, 50) }}</p>
              </div>
            </div>
          </el-card>

          <el-card class="sidebar-card" style="margin-top: 20px;">
            <template #header>
              <h4>报名进度</h4>
            </template>
            <el-progress 
              :percentage="Math.round((activity.currentParticipants / activity.maxParticipants) * 100)" 
              :stroke-width="12"
            />
            <div class="progress-info">
              <span>{{ activity.currentParticipants }} 人已报名</span>
              <span>还剩 {{ activity.maxParticipants - activity.currentParticipants }} 个名额</span>
            </div>
          </el-card>

          <el-card class="sidebar-card" style="margin-top: 20px;" v-if="userStore.isLoggedIn">
            <template #header>
              <h4>我的报名状态</h4>
            </template>
            <div v-if="myRegistration">
              <el-tag :type="getRegStatusType(myRegistration.status)">
                {{ getRegStatusText(myRegistration.status) }}
              </el-tag>
              <p v-if="myRegistration.hours > 0" style="margin-top: 10px; color: #67c23a;">
                服务时长：{{ myRegistration.hours }} 小时
              </p>
            </div>
            <div v-else>
              <p class="text-muted">您尚未报名此活动</p>
            </div>
          </el-card>
        </div>
      </div>

      <div class="empty-state" v-if="!loading && !activity">
        <el-empty description="活动不存在或已被删除" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import request from '@/utils/request'
import { 
  Calendar, 
  Location, 
  User 
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const activity = ref(null)
const organization = ref(null)
const myRegistration = ref(null)

const fetchActivity = async () => {
  loading.value = true
  try {
    const id = route.params.id
    const res = await request.get(`/activities/${id}`)
    activity.value = res
    
    if (res.organization) {
      if (typeof res.organization === 'object') {
        organization.value = res.organization
      } else {
        try {
          const orgRes = await request.get(`/organizations/${res.organization}`)
          organization.value = orgRes
        } catch (e) {
          organization.value = { name: '公益组织' }
        }
      }
    }

    if (userStore.isLoggedIn) {
      try {
        const myRes = await request.get('/activities/my')
        const myList = myRes.registrations || []
        myRegistration.value = myList.find(r => r.activity && (r.activity._id === id || r.activity === id))
      } catch (e) {
        console.error('获取我的报名状态失败', e)
      }
    }
  } catch (error) {
    activity.value = {
      _id: '1',
      title: '敬老院关爱活动',
      description: '前往阳光敬老院看望老人，陪伴聊天、帮忙打扫卫生、表演节目等，给老人们送去温暖和关怀。活动内容包括：\n\n1. 陪伴老人聊天，倾听他们的故事\n2. 帮助打扫卫生，整理房间\n3. 表演节目，给老人带来欢乐\n4. 一起包饺子，共进午餐',
      category: '敬老关爱',
      location: '北京市朝阳区阳光敬老院',
      startDate: new Date(),
      endDate: new Date(Date.now() + 86400000),
      status: 'recruiting',
      currentParticipants: 12,
      maxParticipants: 20,
      estimatedHours: 6
    }
    organization.value = {
      _id: '1',
      name: '阳光志愿者协会',
      description: '致力于社区服务和公益事业的志愿者组织'
    }
  } finally {
    loading.value = false
  }
}

const getStatusType = (status) => {
  const map = {
    'draft': 'info',
    'published': 'primary',
    'recruiting': 'success',
    'ongoing': 'warning',
    'completed': 'info',
    'cancelled': 'danger'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = {
    'draft': '草稿',
    'published': '已发布',
    'recruiting': '招募中',
    'ongoing': '进行中',
    'completed': '已结束',
    'cancelled': '已取消'
  }
  return map[status] || '未知'
}

const getRegStatusType = (status) => {
  const map = {
    'pending': 'warning',
    'approved': 'success',
    'rejected': 'danger',
    'attended': 'success',
    'completed': 'success'
  }
  return map[status] || 'info'
}

const getRegStatusText = (status) => {
  const map = {
    'pending': '待审核',
    'approved': '已通过',
    'rejected': '已拒绝',
    'attended': '已签到',
    'completed': '已完成'
  }
  return map[status] || '未知'
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const truncate = (text, length) => {
  if (!text) return ''
  if (text.length <= length) return text
  return text.substring(0, length) + '...'
}

const goOrgDetail = (id) => {
  if (id) router.push(`/organizations/${id}`)
}

const handleRegister = async () => {
  if (!userStore.isLoggedIn) {
    ElMessage.warning('请先登录')
    router.push({ path: '/login', query: { redirect: route.fullPath } })
    return
  }

  if (userStore.role !== 'volunteer') {
    ElMessage.warning('只有志愿者账号才能报名活动')
    return
  }

  try {
    await ElMessageBox.confirm('确定要报名参加此活动吗？', '确认报名', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    })

    const res = await request.post(`/activities/${route.params.id}/register`)
    ElMessage.success('报名成功，等待审核')
    myRegistration.value = res.registration
    fetchActivity()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error?.response?.data?.message || '报名失败')
    }
  }
}

onMounted(() => {
  fetchActivity()
})
</script>

<style scoped>
.activity-detail-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.activity-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 30px;
  flex-wrap: wrap;
  gap: 20px;
}

.activity-info {
  flex: 1;
}

.activity-title {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 15px 0;
}

.activity-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 30px;
  color: #606266;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
}

.activity-action {
  display: flex;
  align-items: center;
}

.content-grid {
  display: grid;
  grid-template-columns: 1fr 320px;
  gap: 30px;
}

@media (max-width: 900px) {
  .content-grid {
    grid-template-columns: 1fr;
  }
}

.section-card {
  margin-bottom: 0;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
  color: #303133;
}

.content-text {
  line-height: 2;
  color: #606266;
  white-space: pre-wrap;
}

.sidebar-card {
  margin-bottom: 0;
}

.org-info {
  display: flex;
  gap: 12px;
  cursor: pointer;
  transition: opacity 0.3s;
}

.org-info:hover {
  opacity: 0.8;
}

.org-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  font-weight: 600;
  font-size: 22px;
}

.org-detail {
  flex: 1;
  overflow: hidden;
}

.org-name {
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 5px 0;
  color: #303133;
}

.org-desc {
  font-size: 13px;
  color: #909399;
  margin: 0;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  margin-top: 12px;
  font-size: 13px;
  color: #909399;
}

.text-muted {
  color: #909399;
  margin: 0;
}

.empty-state {
  text-align: center;
  padding: 80px 20px;
}
</style>
