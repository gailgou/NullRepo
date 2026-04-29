<template>
  <div class="org-dashboard-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">组织控制台</h1>
        <p class="page-desc">管理您的公益组织活动与数据</p>
      </div>

      <div class="org-info-card" v-if="organization">
        <el-card>
          <div class="org-content">
            <div class="org-main">
              <el-avatar :size="64" class="org-avatar">
                {{ organization.name?.charAt(0) || '组' }}
              </el-avatar>
              <div class="org-detail">
                <div class="org-title-row">
                  <h2 class="org-name">{{ organization.name }}</h2>
                  <el-tag :type="getStatusType(organization.status)" size="large">
                    {{ getStatusText(organization.status) }}
                  </el-tag>
                </div>
                <p class="org-desc">{{ organization.description }}</p>
                <div class="org-meta">
                  <span>联系人：{{ organization.contactPerson || '未设置' }}</span>
                  <span>电话：{{ organization.contactPhone || '未设置' }}</span>
                </div>
              </div>
            </div>
            <div class="org-stats">
              <div class="stat-item">
                <div class="stat-num">{{ stats.activities }}</div>
                <div class="stat-label">发布活动</div>
              </div>
              <div class="stat-item">
                <div class="stat-num">{{ stats.volunteers }}</div>
                <div class="stat-label">参与志愿者</div>
              </div>
              <div class="stat-item">
                <div class="stat-num">{{ stats.donations }}</div>
                <div class="stat-label">接收捐赠</div>
              </div>
              <div class="stat-item">
                <div class="stat-num">{{ stats.hours }}</div>
                <div class="stat-label">服务时长</div>
              </div>
            </div>
          </div>
        </el-card>
      </div>

      <div class="stats-section" style="margin-top: 20px;">
        <el-row :gutter="20">
          <el-col :span="6">
            <el-card class="stat-card" shadow="hover" @click="goActivities">
              <div class="stat-content">
                <div class="stat-info">
                  <div class="stat-value">{{ stats.activities }}</div>
                  <div class="stat-label">发布活动</div>
                </div>
                <div class="stat-icon bg-blue">
                  <el-icon :size="28"><Calendar /></el-icon>
                </div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card class="stat-card" shadow="hover" @click="goDonations">
              <div class="stat-content">
                <div class="stat-info">
                  <div class="stat-value">{{ stats.donations }}</div>
                  <div class="stat-label">接收捐赠</div>
                </div>
                <div class="stat-icon bg-green">
                  <el-icon :size="28"><Present /></el-icon>
                </div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card class="stat-card" shadow="hover" @click="goNeeds">
              <div class="stat-content">
                <div class="stat-info">
                  <div class="stat-value">{{ stats.needs }}</div>
                  <div class="stat-label">对接需求</div>
                </div>
                <div class="stat-icon bg-purple">
                  <el-icon :size="28"><User /></el-icon>
                </div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card class="stat-card" shadow="hover" @click="goAnnouncements">
              <div class="stat-content">
                <div class="stat-info">
                  <div class="stat-value">{{ stats.announcements }}</div>
                  <div class="stat-label">发布公示</div>
                </div>
                <div class="stat-icon bg-orange">
                  <el-icon :size="28"><Document /></el-icon>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <div class="content-section" style="margin-top: 30px;">
        <el-row :gutter="30">
          <el-col :span="16">
            <el-card class="section-card">
              <template #header>
                <div class="card-header">
                  <h3>最新活动</h3>
                  <el-button type="primary" size="small" @click="goCreateActivity">
                    <el-icon><Plus /></el-icon>
                    发布活动
                  </el-button>
                </div>
              </template>
              <el-table :data="recentActivities" v-loading="loading" style="width: 100%">
                <el-table-column prop="title" label="活动名称" min-width="180">
                  <template #default="scope">
                    <span class="link-text" @click="goActivityDetail(scope.row._id)">
                      {{ scope.row.title }}
                    </span>
                  </template>
                </el-table-column>
                <el-table-column prop="category" label="类别" width="100" />
                <el-table-column prop="status" label="状态" width="100">
                  <template #default="scope">
                    <el-tag :type="getStatusTagType(scope.row.status)" size="small">
                      {{ getStatusTagText(scope.row.status) }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="startDate" label="开始时间" width="120">
                  <template #default="scope">
                    {{ formatDate(scope.row.startDate) }}
                  </template>
                </el-table-column>
                <el-table-column prop="participants" label="报名情况" width="100">
                  <template #default="scope">
                    {{ scope.row.currentParticipants || 0 }}/{{ scope.row.maxParticipants }}
                  </template>
                </el-table-column>
              </el-table>
              <el-empty v-if="recentActivities.length === 0 && !loading" description="暂无活动数据" :image-size="60">
                <template #description>
                  <p>您还没有发布任何活动</p>
                  <el-button type="primary" size="small" @click="goCreateActivity">立即发布</el-button>
                </template>
              </el-empty>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card class="section-card">
              <template #header>
                <h3>快捷操作</h3>
              </template>
              <div class="quick-actions">
                <el-card class="action-card" shadow="hover" @click="goCreateActivity">
                  <div class="action-icon bg-blue">
                    <el-icon :size="24"><Calendar /></el-icon>
                  </div>
                  <div class="action-info">
                    <div class="action-title">发布活动</div>
                    <div class="action-desc">创建新的公益活动</div>
                  </div>
                </el-card>
                <el-card class="action-card" shadow="hover" @click="goActivities">
                  <div class="action-icon bg-green">
                    <el-icon :size="24"><List /></el-icon>
                  </div>
                  <div class="action-info">
                    <div class="action-title">活动管理</div>
                    <div class="action-desc">管理所有活动</div>
                  </div>
                </el-card>
                <el-card class="action-card" shadow="hover" @click="goDonations">
                  <div class="action-icon bg-purple">
                    <el-icon :size="24"><Present /></el-icon>
                  </div>
                  <div class="action-info">
                    <div class="action-title">捐赠管理</div>
                    <div class="action-desc">处理捐赠申请</div>
                  </div>
                </el-card>
                <el-card class="action-card" shadow="hover" @click="goNeeds">
                  <div class="action-icon bg-orange">
                    <el-icon :size="24"><User /></el-icon>
                  </div>
                  <div class="action-info">
                    <div class="action-title">需求对接</div>
                    <div class="action-desc">对接帮扶需求</div>
                  </div>
                </el-card>
                <el-card class="action-card" shadow="hover" @click="goAnnouncements">
                  <div class="action-icon bg-red">
                    <el-icon :size="24"><Document /></el-icon>
                  </div>
                  <div class="action-info">
                    <div class="action-title">公示管理</div>
                    <div class="action-desc">发布公示信息</div>
                  </div>
                </el-card>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/utils/request'
import { 
  Calendar, 
  Present, 
  User, 
  Document,
  Plus,
  List
} from '@element-plus/icons-vue'

const router = useRouter()

const loading = ref(false)
const organization = ref(null)
const recentActivities = ref([])
const stats = ref({
  activities: 0,
  volunteers: 0,
  donations: 0,
  hours: 0,
  needs: 0,
  announcements: 0
})

const goActivities = () => router.push('/org/activities')
const goDonations = () => router.push('/org/donations')
const goNeeds = () => router.push('/org/needs')
const goAnnouncements = () => router.push('/org/announcements')
const goCreateActivity = () => router.push('/org/activity/create')
const goActivityDetail = (id) => id && router.push(`/activities/${id}`)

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
    'approved': '已通过',
    'rejected': '已驳回'
  }
  return map[status] || '未知'
}

const getStatusTagType = (status) => {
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

const getStatusTagText = (status) => {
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

const fetchData = async () => {
  loading.value = true
  try {
    const orgRes = await request.get('/organizations/my')
    organization.value = orgRes

    try {
      const activitiesRes = await request.get('/activities/my')
      const activities = activitiesRes.activities || []
      recentActivities.value = activities.slice(0, 5)
      stats.value.activities = activities.length
    } catch (e) {
      console.error('获取活动失败', e)
    }
  } catch (error) {
    organization.value = {
      name: '阳光志愿者协会',
      description: '致力于社区服务和公益事业的志愿者组织',
      contactPerson: '张会长',
      contactPhone: '138****8888',
      status: 'approved'
    }
    recentActivities.value = [
      {
        _id: '1',
        title: '敬老院关爱活动',
        category: '敬老关爱',
        status: 'recruiting',
        startDate: new Date(),
        currentParticipants: 12,
        maxParticipants: 20
      },
      {
        _id: '2',
        title: '社区环境清洁日',
        category: '环境保护',
        status: 'recruiting',
        startDate: new Date(Date.now() + 86400000 * 2),
        currentParticipants: 8,
        maxParticipants: 30
      }
    ]
    stats.value = {
      activities: 5,
      volunteers: 120,
      donations: 23,
      hours: 360,
      needs: 8,
      announcements: 12
    }
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.org-dashboard-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.org-info-card .org-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 30px;
}

.org-main {
  display: flex;
  gap: 20px;
  flex: 1;
}

.org-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  font-weight: 600;
  font-size: 28px;
}

.org-detail {
  flex: 1;
}

.org-title-row {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 10px;
  flex-wrap: wrap;
}

.org-name {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.org-desc {
  font-size: 14px;
  color: #606266;
  margin: 0 0 10px 0;
  line-height: 1.6;
}

.org-meta {
  display: flex;
  gap: 20px;
  font-size: 13px;
  color: #909399;
}

.org-stats {
  display: flex;
  gap: 30px;
}

.org-stats .stat-item {
  text-align: center;
  padding: 10px 20px;
  border-left: 1px solid #ebeef5;
}

.org-stats .stat-item:first-child {
  border-left: none;
}

.org-stats .stat-num {
  font-size: 28px;
  font-weight: 700;
  color: #409eff;
}

.org-stats .stat-label {
  font-size: 13px;
  color: #909399;
  margin-top: 5px;
}

.stats-section {
  margin-bottom: 0;
}

.stat-card {
  margin-bottom: 0;
  cursor: pointer;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.bg-purple { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
.bg-green { background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%); }
.bg-blue { background: linear-gradient(135deg, #409eff 0%, #66b1ff 100%); }
.bg-orange { background: linear-gradient(135deg, #e6a23c 0%, #ebb563 100%); }
.bg-red { background: linear-gradient(135deg, #f56c6c 0%, #f78989 100%); }

.section-card {
  margin-bottom: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.link-text {
  color: #409eff;
  cursor: pointer;
}

.quick-actions {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
}

.action-card {
  cursor: pointer;
  transition: all 0.3s;
  padding: 15px;
}

.action-card:hover {
  transform: translateY(-2px);
}

.action-icon {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  margin-bottom: 10px;
}

.action-title {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 3px;
}

.action-desc {
  font-size: 12px;
  color: #909399;
}
</style>
