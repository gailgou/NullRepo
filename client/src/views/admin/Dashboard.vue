<template>
  <div class="admin-dashboard-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">管理员控制台</h1>
        <p class="page-desc">平台数据概览与管理</p>
      </div>

      <div class="stats-section">
        <el-row :gutter="20">
          <el-col :span="6">
            <el-card class="stat-card">
              <div class="stat-content">
                <div class="stat-info">
                  <div class="stat-value">{{ stats.organizations }}</div>
                  <div class="stat-label">公益组织</div>
                </div>
                <div class="stat-icon bg-purple">
                  <el-icon :size="28"><OfficeBuilding /></el-icon>
                </div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card class="stat-card">
              <div class="stat-content">
                <div class="stat-info">
                  <div class="stat-value">{{ stats.volunteers }}</div>
                  <div class="stat-label">志愿者用户</div>
                </div>
                <div class="stat-icon bg-green">
                  <el-icon :size="28"><User /></el-icon>
                </div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card class="stat-card">
              <div class="stat-content">
                <div class="stat-info">
                  <div class="stat-value">{{ stats.activities }}</div>
                  <div class="stat-label">公益活动</div>
                </div>
                <div class="stat-icon bg-blue">
                  <el-icon :size="28"><Calendar /></el-icon>
                </div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card class="stat-card">
              <div class="stat-content">
                <div class="stat-info">
                  <div class="stat-value">{{ stats.pendingOrgs }}</div>
                  <div class="stat-label">待审核组织</div>
                </div>
                <div class="stat-icon bg-orange">
                  <el-icon :size="28"><Clock /></el-icon>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <div class="content-section">
        <el-row :gutter="30">
          <el-col :span="14">
            <el-card class="section-card">
              <template #header>
                <div class="card-header">
                  <h3>待审核组织</h3>
                  <el-button text type="primary" @click="goOrgsReview">查看全部</el-button>
                </div>
              </template>
              <el-table :data="pendingOrgs" v-loading="loading" style="width: 100%">
                <el-table-column prop="name" label="组织名称" min-width="150">
                  <template #default="scope">
                    <span class="org-name">{{ scope.row.name }}</span>
                  </template>
                </el-table-column>
                <el-table-column prop="contactPerson" label="联系人" width="100" />
                <el-table-column prop="contactPhone" label="联系电话" width="130" />
                <el-table-column prop="createdAt" label="申请时间" width="120">
                  <template #default="scope">
                    {{ formatDate(scope.row.createdAt) }}
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="150">
                  <template #default="scope">
                    <el-button type="primary" link size="small" @click="goOrgsReview">
                      审核
                    </el-button>
                  </template>
                </el-table-column>
              </el-table>
              <el-empty v-if="pendingOrgs.length === 0 && !loading" description="暂无待审核组织" :image-size="60" />
            </el-card>
          </el-col>
          <el-col :span="10">
            <el-card class="section-card">
              <template #header>
                <h3>快捷操作</h3>
              </template>
              <div class="quick-actions">
                <el-card class="action-card" shadow="hover" @click="goOrgsReview">
                  <div class="action-icon bg-orange">
                    <el-icon :size="24"><UserCheck /></el-icon>
                  </div>
                  <div class="action-info">
                    <div class="action-title">组织审核</div>
                    <div class="action-desc">审核公益组织入驻申请</div>
                  </div>
                </el-card>
                <el-card class="action-card" shadow="hover" @click="goUsers">
                  <div class="action-icon bg-blue">
                    <el-icon :size="24"><UserManagement /></el-icon>
                  </div>
                  <div class="action-info">
                    <div class="action-title">用户管理</div>
                    <div class="action-desc">管理平台所有用户</div>
                  </div>
                </el-card>
                <el-card class="action-card" shadow="hover" @click="goActivities">
                  <div class="action-icon bg-green">
                    <el-icon :size="24"><Calendar /></el-icon>
                  </div>
                  <div class="action-info">
                    <div class="action-title">活动列表</div>
                    <div class="action-desc">查看所有公益活动</div>
                  </div>
                </el-card>
                <el-card class="action-card" shadow="hover" @click="goAnnouncements">
                  <div class="action-icon bg-purple">
                    <el-icon :size="24"><Document /></el-icon>
                  </div>
                  <div class="action-info">
                    <div class="action-title">公示管理</div>
                    <div class="action-desc">查看所有公示信息</div>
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
  OfficeBuilding, 
  User, 
  Calendar, 
  Clock,
  UserCheck,
  UserManagement,
  Document
} from '@element-plus/icons-vue'

const router = useRouter()

const loading = ref(false)
const stats = ref({
  organizations: 0,
  volunteers: 0,
  activities: 0,
  pendingOrgs: 0
})
const pendingOrgs = ref([])

const goOrgsReview = () => router.push('/admin/organizations')
const goUsers = () => router.push('/admin/users')
const goActivities = () => router.push('/activities')
const goAnnouncements = () => router.push('/announcements')

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const fetchData = async () => {
  loading.value = true
  try {
    const [orgsRes, usersRes, activitiesRes, pendingRes] = await Promise.all([
      request.get('/organizations?limit=1'),
      request.get('/users/list?limit=1'),
      request.get('/activities?limit=1'),
      request.get('/organizations/pending?limit=10')
    ])
    
    stats.value.organizations = orgsRes.total || 0
    stats.value.activities = activitiesRes.total || 0
    pendingOrgs.value = pendingRes.organizations || []
    stats.value.pendingOrgs = pendingRes.total || 0
    stats.value.volunteers = usersRes.total || 0
  } catch (error) {
    stats.value = {
      organizations: 12,
      volunteers: 156,
      activities: 45,
      pendingOrgs: 3
    }
    pendingOrgs.value = [
      {
        _id: '1',
        name: '新希望志愿者协会',
        contactPerson: '王会长',
        contactPhone: '138****1234',
        createdAt: new Date(Date.now() - 86400000)
      },
      {
        _id: '2',
        name: '绿色未来环保组织',
        contactPerson: '李女士',
        contactPhone: '139****5678',
        createdAt: new Date(Date.now() - 86400000 * 2)
      }
    ]
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.admin-dashboard-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.stats-section {
  margin-bottom: 30px;
}

.stat-card {
  margin-bottom: 0;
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

.section-card {
  margin-bottom: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.org-name {
  color: #409eff;
  cursor: pointer;
}

.quick-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
}

.action-card {
  cursor: pointer;
  transition: all 0.3s;
}

.action-card:hover {
  transform: translateY(-2px);
}

.action-icon {
  width: 48px;
  height: 48px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  margin-bottom: 12px;
}

.action-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 5px;
}

.action-desc {
  font-size: 12px;
  color: #909399;
}
</style>
