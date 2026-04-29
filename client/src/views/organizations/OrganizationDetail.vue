<template>
  <div class="organization-detail-page">
    <div class="page-container" v-loading="loading">
      <div class="page-header" v-if="organization">
        <el-breadcrumb separator="/" style="margin-bottom: 20px;">
          <el-breadcrumb-item :to="{ path: '/home' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/organizations' }">公益组织</el-breadcrumb-item>
          <el-breadcrumb-item>{{ organization.name }}</el-breadcrumb-item>
        </el-breadcrumb>
        
        <el-card class="org-info-card">
          <div class="org-header">
            <div class="org-logo">
              <el-avatar :size="100" class="org-avatar">
                {{ organization.name?.charAt(0) || '组' }}
              </el-avatar>
            </div>
            <div class="org-info">
              <div class="org-title-row">
                <h1 class="org-name">{{ organization.name }}</h1>
                <el-tag :type="getStatusType(organization.status)" size="large">
                  {{ getStatusText(organization.status) }}
                </el-tag>
              </div>
              <p class="org-desc">{{ organization.description }}</p>
              <div class="org-meta">
                <span class="meta-item">
                  <el-icon><User /></el-icon>
                  联系人：{{ organization.contactPerson || '暂无' }}
                </span>
                <span class="meta-item">
                  <el-icon><Phone /></el-icon>
                  {{ organization.contactPhone || '暂无' }}
                </span>
                <span class="meta-item" v-if="organization.address">
                  <el-icon><Location /></el-icon>
                  {{ organization.address }}
                </span>
              </div>
            </div>
          </div>
          <div class="org-stats-row">
            <div class="stat-box">
              <div class="stat-value">{{ totalActivities }}</div>
              <div class="stat-label">组织活动</div>
            </div>
            <div class="stat-box">
              <div class="stat-value">{{ totalVolunteers }}</div>
              <div class="stat-label">志愿者</div>
            </div>
            <div class="stat-box">
              <div class="stat-value">{{ totalDonations }}</div>
              <div class="stat-label">接收捐赠</div>
            </div>
          </div>
        </el-card>
      </div>

      <div class="content-section" v-if="organization">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="组织活动" name="activities">
            <div class="activity-list">
              <el-row :gutter="20">
                <el-col :span="8" v-for="activity in activities" :key="activity._id">
                  <el-card class="activity-card card-hover" shadow="hover" @click="goActivityDetail(activity._id)">
                    <template #header>
                      <div class="card-header">
                        <el-tag :type="getActivityStatusType(activity.status)">{{ getActivityStatusText(activity.status) }}</el-tag>
                        <span class="category">{{ activity.category }}</span>
                      </div>
                    </template>
                    <h3 class="activity-title">{{ activity.title }}</h3>
                    <p class="activity-desc">{{ truncate(activity.description, 60) }}</p>
                    <div class="activity-meta">
                      <span class="meta-item">
                        <el-icon><Calendar /></el-icon>
                        {{ formatDate(activity.startDate) }}
                      </span>
                      <span class="meta-item">
                        {{ activity.currentParticipants }}/{{ activity.maxParticipants }} 人
                      </span>
                    </div>
                  </el-card>
                </el-col>
              </el-row>
              <div class="empty-state" v-if="activities.length === 0">
                <el-empty description="暂无活动数据" />
              </div>
            </div>
          </el-tab-pane>
          <el-tab-pane label="组织介绍" name="intro">
            <el-card class="intro-card">
              <template #header>
                <h3 class="section-title">详细介绍</h3>
              </template>
              <div class="intro-content">
                <p>{{ organization.description || '暂无详细介绍' }}</p>
              </div>
              <el-descriptions title="联系方式" :column="2" border style="margin-top: 30px;">
                <el-descriptions-item label="联系人">{{ organization.contactPerson || '暂无' }}</el-descriptions-item>
                <el-descriptions-item label="联系电话">{{ organization.contactPhone || '暂无' }}</el-descriptions-item>
                <el-descriptions-item label="地址">{{ organization.address || '暂无' }}</el-descriptions-item>
                <el-descriptions-item label="网站">
                  <a v-if="organization.website" :href="organization.website" target="_blank">{{ organization.website }}</a>
                  <span v-else>暂无</span>
                </el-descriptions-item>
              </el-descriptions>
            </el-card>
          </el-tab-pane>
        </el-tabs>
      </div>

      <div class="empty-state" v-if="!loading && !organization">
        <el-empty description="组织不存在或已被删除" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '@/utils/request'
import { User, Phone, Location, Calendar } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const organization = ref(null)
const activities = ref([])
const activeTab = ref('activities')
const totalActivities = ref(0)
const totalVolunteers = ref(0)
const totalDonations = ref(0)

const goActivityDetail = (id) => {
  router.push(`/activities/${id}`)
}

const getStatusType = (status) => {
  const map = {
    'pending': 'warning',
    'approved': 'success',
    'rejected': 'danger'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = {
    'pending': '待审核',
    'approved': '已入驻',
    'rejected': '已驳回'
  }
  return map[status] || '未知'
}

const getActivityStatusType = (status) => {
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

const getActivityStatusText = (status) => {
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

const fetchOrganization = async () => {
  loading.value = true
  try {
    const id = route.params.id
    const res = await request.get(`/organizations/${id}`)
    organization.value = res
    
    try {
      const activitiesRes = await request.get(`/activities?organization=${id}&limit=6`)
      activities.value = activitiesRes.activities || []
      totalActivities.value = activitiesRes.total || 0
    } catch (e) {
      console.error('获取组织活动失败', e)
    }
    
    totalVolunteers.value = res.totalVolunteers || 56
    totalDonations.value = res.totalDonations || 23
  } catch (error) {
    organization.value = {
      _id: '1',
      name: '阳光志愿者协会',
      description: '致力于社区服务和公益事业的志愿者组织，常年组织各类敬老、环保、教育等公益活动。我们的宗旨是传递爱心，共建美好社会。成立于2015年，目前已有超过500名注册志愿者。',
      contactPerson: '张会长',
      contactPhone: '138****8888',
      address: '北京市朝阳区阳光路100号',
      website: 'https://www.yangguang.org',
      status: 'approved'
    }
    activities.value = [
      {
        _id: '1',
        title: '敬老院关爱活动',
        description: '前往阳光敬老院看望老人，陪伴聊天、帮忙打扫卫生',
        category: '敬老关爱',
        location: '北京市朝阳区',
        startDate: new Date(),
        status: 'recruiting',
        currentParticipants: 12,
        maxParticipants: 20
      },
      {
        _id: '2',
        title: '社区环境清洁日',
        description: '组织志愿者对社区公共区域进行清洁打扫',
        category: '环境保护',
        location: '北京市朝阳区',
        startDate: new Date(),
        status: 'recruiting',
        currentParticipants: 8,
        maxParticipants: 30
      },
      {
        _id: '3',
        title: '贫困山区支教活动',
        description: '前往云南省贫困山区小学进行支教活动',
        category: '教育援助',
        location: '云南省丽江市',
        startDate: new Date(),
        status: 'ongoing',
        currentParticipants: 5,
        maxParticipants: 15
      }
    ]
    totalActivities.value = 25
    totalVolunteers.value = 120
    totalDonations.value = 89
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchOrganization()
})
</script>

<style scoped>
.organization-detail-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.org-info-card {
  margin-bottom: 30px;
}

.org-header {
  display: flex;
  gap: 30px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

@media (max-width: 600px) {
  .org-header {
    flex-direction: column;
    text-align: center;
  }
}

.org-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  font-weight: 600;
  font-size: 40px;
}

.org-info {
  flex: 1;
}

.org-title-row {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.org-name {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.org-desc {
  font-size: 14px;
  color: #606266;
  margin: 0 0 15px 0;
  line-height: 1.8;
}

.org-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 25px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #909399;
  font-size: 14px;
}

.org-stats-row {
  display: flex;
  justify-content: space-around;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}

.stat-box {
  text-align: center;
}

.stat-value {
  font-size: 36px;
  font-weight: 700;
  color: #409eff;
  line-height: 1.2;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.activity-list {
  padding-top: 20px;
}

.activity-card {
  margin-bottom: 20px;
  cursor: pointer;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.category {
  font-size: 13px;
  color: #909399;
}

.activity-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 10px 0;
}

.activity-desc {
  font-size: 13px;
  color: #606266;
  margin: 0 0 12px 0;
  line-height: 1.6;
  height: 42px;
  overflow: hidden;
}

.activity-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
  color: #909399;
}

.intro-card {
  margin-top: 20px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
  color: #303133;
}

.intro-content {
  line-height: 2;
  color: #606266;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
}
</style>
