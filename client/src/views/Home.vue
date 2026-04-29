<template>
  <div class="home-container">
    <div class="hero-section">
      <div class="hero-content">
        <h1 class="hero-title">传递爱心，共建美好社会</h1>
        <p class="hero-desc">
          连接志愿者、公益组织和有需要帮助的人群，让每一份爱心都能传递到需要的地方
        </p>
        <div class="hero-buttons">
          <el-button type="primary" size="large" @click="goActivities">
            <el-icon><Calendar /></el-icon>
            浏览活动
          </el-button>
          <el-button size="large" @click="goOrganizations">
            <el-icon><OfficeBuilding /></el-icon>
            公益组织
          </el-button>
        </div>
      </div>
    </div>

    <div class="stats-section">
      <div class="page-container">
        <el-row :gutter="20">
          <el-col :span="6">
            <div class="stat-card gradient-bg">
              <div class="stat-value">{{ stats.organizations }}</div>
              <div class="stat-label">入驻组织</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-card gradient-green">
              <div class="stat-value">{{ stats.activities }}</div>
              <div class="stat-label">公益活动</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-card gradient-orange">
              <div class="stat-value">{{ stats.volunteers }}</div>
              <div class="stat-label">志愿者</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-card gradient-blue">
              <div class="stat-value">{{ stats.donations }}</div>
              <div class="stat-label">爱心捐赠</div>
            </div>
          </el-col>
        </el-row>
      </div>
    </div>

    <div class="section">
      <div class="page-container">
        <div class="section-header">
          <h2 class="section-title">热门公益活动</h2>
          <el-button text @click="goActivities">查看更多 →</el-button>
        </div>
        <el-row :gutter="20">
          <el-col :span="8" v-for="activity in featuredActivities" :key="activity._id">
            <el-card class="activity-card card-hover" shadow="hover">
              <template #header>
                <div class="card-header">
                  <el-tag :type="getActivityStatusType(activity.status)">{{ getActivityStatusText(activity.status) }}</el-tag>
                  <span class="category">{{ activity.category }}</span>
                </div>
              </template>
              <h3 class="activity-title" @click="goActivityDetail(activity._id)">{{ activity.title }}</h3>
              <p class="activity-desc">{{ activity.description | truncate(80) }}</p>
              <div class="activity-meta">
                <span class="meta-item">
                  <el-icon><Location /></el-icon>
                  {{ activity.location | truncate(15) }}
                </span>
                <span class="meta-item">
                  <el-icon><Calendar /></el-icon>
                  {{ formatDate(activity.startDate) }}
                </span>
              </div>
              <el-progress 
                :percentage="Math.round((activity.currentParticipants / activity.maxParticipants) * 100)" 
                :stroke-width="8"
                style="margin-top: 15px;"
              />
              <div class="participants-info">
                <span>{{ activity.currentParticipants }}/{{ activity.maxParticipants }} 人已报名</span>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </div>

    <div class="section section-alt">
      <div class="page-container">
        <div class="section-header">
          <h2 class="section-title">公益组织</h2>
          <el-button text @click="goOrganizations">查看更多 →</el-button>
        </div>
        <el-row :gutter="20">
          <el-col :span="6" v-for="org in featuredOrganizations" :key="org._id">
            <el-card class="org-card card-hover" shadow="hover" @click="goOrgDetail(org._id)">
              <div class="org-logo">
                <el-avatar :size="64" class="org-avatar">
                  {{ org.name.charAt(0) }}
                </el-avatar>
              </div>
              <h3 class="org-name">{{ org.name }}</h3>
              <p class="org-desc">{{ org.description | truncate(50) }}</p>
              <div class="org-stats">
                <span class="stat-item">
                  <strong>{{ org.totalActivities || 0 }}</strong> 活动
                </span>
                <span class="stat-item">
                  <strong>{{ org.totalVolunteers || 0 }}</strong> 志愿者
                </span>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </div>

    <div class="section">
      <div class="page-container">
        <div class="section-header">
          <h2 class="section-title">帮扶需求</h2>
          <el-button text @click="goNeeds">查看更多 →</el-button>
        </div>
        <el-row :gutter="20">
          <el-col :span="8" v-for="need in featuredNeeds" :key="need._id">
            <el-card class="need-card card-hover" shadow="hover" @click="goNeedDetail(need._id)">
              <div class="need-header">
                <el-tag :type="getNeedUrgencyType(need.urgency)" size="small">
                  {{ getNeedUrgencyText(need.urgency) }}
                </el-tag>
                <el-tag size="small">{{ need.category }}</el-tag>
              </div>
              <h3 class="need-title">{{ need.title }}</h3>
              <p class="need-desc">{{ need.description | truncate(60) }}</p>
              <div class="need-footer">
                <span class="location">
                  <el-icon><Location /></el-icon>
                  {{ need.location | truncate(12) }}
                </span>
                <el-tag :type="getNeedStatusType(need.status)" size="small">
                  {{ getNeedStatusText(need.status) }}
                </el-tag>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </div>

    <div class="section cta-section">
      <div class="page-container text-center">
        <h2 class="cta-title">加入我们，传递爱心</h2>
        <p class="cta-desc">
          无论您是想成为志愿者、捐赠物资，还是需要帮助，我们都在这里为您服务
        </p>
        <div class="cta-buttons">
          <el-button type="primary" size="large" @click="goRegister" v-if="!userStore.isLoggedIn">
            立即注册
          </el-button>
          <el-button size="large" @click="goActivities">
            浏览活动
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import request from '@/utils/request'
import { 
  Calendar, 
  OfficeBuilding, 
  Location 
} from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const stats = ref({
  organizations: 0,
  activities: 0,
  volunteers: 0,
  donations: 0
})

const featuredActivities = ref([])
const featuredOrganizations = ref([])
const featuredNeeds = ref([])

const goActivities = () => router.push('/activities')
const goOrganizations = () => router.push('/organizations')
const goNeeds = () => router.push('/needs')
const goRegister = () => router.push('/register')
const goActivityDetail = (id) => router.push(`/activities/${id}`)
const goOrgDetail = (id) => router.push(`/organizations/${id}`)
const goNeedDetail = (id) => router.push(`/needs/${id}`)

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

const getNeedUrgencyType = (urgency) => {
  const map = {
    'low': 'info',
    'medium': 'primary',
    'high': 'warning',
    'urgent': 'danger'
  }
  return map[urgency] || 'info'
}

const getNeedUrgencyText = (urgency) => {
  const map = {
    'low': '低',
    'medium': '中',
    'high': '高',
    'urgent': '紧急'
  }
  return map[urgency] || '中'
}

const getNeedStatusType = (status) => {
  const map = {
    'pending': 'info',
    'published': 'primary',
    'matched': 'warning',
    'processing': 'warning',
    'completed': 'success',
    'cancelled': 'info'
  }
  return map[status] || 'info'
}

const getNeedStatusText = (status) => {
  const map = {
    'pending': '待审核',
    'published': '已发布',
    'matched': '已对接',
    'processing': '处理中',
    'completed': '已完成',
    'cancelled': '已取消'
  }
  return map[status] || '未知'
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getMonth() + 1}/${d.getDate()}`
}

const truncate = (text, length) => {
  if (!text) return ''
  if (text.length <= length) return text
  return text.substring(0, length) + '...'
}

const fetchData = async () => {
  try {
    const [activitiesRes, orgsRes, needsRes] = await Promise.all([
      request.get('/activities?limit=6'),
      request.get('/organizations?limit=4'),
      request.get('/needs?limit=6')
    ])
    
    featuredActivities.value = activitiesRes.activities || []
    featuredOrganizations.value = orgsRes.organizations || []
    featuredNeeds.value = needsRes.needs || []
    
    stats.value = {
      organizations: orgsRes.total || 0,
      activities: activitiesRes.total || 0,
      volunteers: 156,
      donations: 89
    }
  } catch (error) {
    featuredActivities.value = [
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
        status: 'recruiting',
        currentParticipants: 5,
        maxParticipants: 15
      }
    ]
    
    featuredOrganizations.value = [
      { _id: '1', name: '阳光志愿者协会', description: '致力于社区服务和公益事业', totalActivities: 25, totalVolunteers: 120 },
      { _id: '2', name: '爱心基金会', description: '专注于贫困地区儿童教育援助', totalActivities: 18, totalVolunteers: 89 },
      { _id: '3', name: '绿色环保联盟', description: '致力于环境保护和生态建设', totalActivities: 15, totalVolunteers: 67 },
      { _id: '4', name: '医疗救助队', description: '提供医疗志愿服务和健康检查', totalActivities: 12, totalVolunteers: 45 }
    ]
    
    featuredNeeds.value = [
      { _id: '1', title: '希望获得课外辅导', description: '六年级学生数学成绩不太好，希望有志愿者帮助辅导', category: '教育辅导', location: '北京市海淀区', urgency: 'medium', status: 'published' },
      { _id: '2', title: '独居老人需要陪伴', description: '80岁独居老人希望有人定期看望陪伴', category: '敬老关爱', location: '北京市朝阳区', urgency: 'high', status: 'matched' },
      { _id: '3', title: '需要旧衣物捐赠', description: '山区小学需要冬季衣物', category: '物资需求', location: '云南省大理州', urgency: 'urgent', status: 'published' }
    ]
    
    stats.value = {
      organizations: 12,
      activities: 45,
      volunteers: 156,
      donations: 89
    }
  }
}

onMounted(() => {
  fetchData()
})
</script>

<script>
export default {
  filters: {
    truncate(text, length) {
      if (!text) return ''
      if (text.length <= length) return text
      return text.substring(0, length) + '...'
    }
  }
}
</script>

<style scoped>
.home-container {
  min-height: 100%;
}

.hero-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 80px 20px;
  text-align: center;
  color: #fff;
}

.hero-content {
  max-width: 800px;
  margin: 0 auto;
}

.hero-title {
  font-size: 42px;
  font-weight: 700;
  margin: 0 0 20px 0;
}

.hero-desc {
  font-size: 18px;
  opacity: 0.9;
  margin: 0 0 40px 0;
  line-height: 1.6;
}

.hero-buttons {
  display: flex;
  justify-content: center;
  gap: 20px;
}

.hero-buttons .el-button {
  padding: 15px 40px;
  font-size: 16px;
}

.stats-section {
  margin-top: -40px;
  position: relative;
  z-index: 10;
}

.stat-card {
  padding: 30px 20px;
  border-radius: 12px;
  color: #fff;
  text-align: center;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  transition: transform 0.3s;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-value {
  font-size: 42px;
  font-weight: 700;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 16px;
  opacity: 0.9;
}

.section {
  padding: 60px 0;
}

.section-alt {
  background: #fff;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.section-title {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.activity-card {
  margin-bottom: 20px;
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
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 12px 0;
  cursor: pointer;
  transition: color 0.3s;
}

.activity-title:hover {
  color: #409eff;
}

.activity-desc {
  font-size: 14px;
  color: #606266;
  margin: 0 0 15px 0;
  line-height: 1.6;
}

.activity-meta {
  display: flex;
  gap: 20px;
  color: #909399;
  font-size: 13px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 5px;
}

.participants-info {
  margin-top: 8px;
  font-size: 13px;
  color: #909399;
}

.org-card {
  text-align: center;
  cursor: pointer;
}

.org-logo {
  margin-bottom: 15px;
}

.org-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  font-weight: 600;
  font-size: 24px;
}

.org-name {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 10px 0;
}

.org-desc {
  font-size: 13px;
  color: #909399;
  margin: 0 0 15px 0;
}

.org-stats {
  display: flex;
  justify-content: center;
  gap: 20px;
  font-size: 13px;
  color: #606266;
}

.need-card {
  cursor: pointer;
}

.need-header {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}

.need-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 10px 0;
}

.need-desc {
  font-size: 13px;
  color: #606266;
  margin: 0 0 15px 0;
  line-height: 1.6;
}

.need-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.location {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #909399;
}

.cta-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.cta-title {
  font-size: 32px;
  font-weight: 600;
  margin: 0 0 15px 0;
}

.cta-desc {
  font-size: 16px;
  opacity: 0.9;
  margin: 0 0 30px 0;
}

.cta-buttons {
  display: flex;
  justify-content: center;
  gap: 20px;
}

.cta-buttons .el-button {
  padding: 12px 40px;
  font-size: 16px;
}

@media (max-width: 768px) {
  .hero-title {
    font-size: 28px;
  }
  
  .hero-desc {
    font-size: 16px;
  }
  
  .hero-buttons {
    flex-direction: column;
  }
  
  .section-title {
    font-size: 22px;
  }
}
</style>
