<template>
  <div class="organization-list-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">公益组织</h1>
        <p class="page-desc">浏览各公益组织，了解他们的公益项目</p>
      </div>
      
      <div class="filter-section">
        <el-input 
          v-model="searchKeyword" 
          placeholder="搜索组织名称" 
          style="width: 300px; margin-right: 15px;"
          clearable
          @clear="fetchOrganizations"
          @keyup.enter="fetchOrganizations"
        >
          <template #append>
            <el-button @click="fetchOrganizations" :icon="Search" />
          </template>
        </el-input>
        <el-button type="primary" :icon="Plus" v-if="userStore.isLoggedIn && userStore.role === 'organization'" @click="goRegister">
          申请入驻
        </el-button>
      </div>

      <div class="organization-grid" v-loading="loading">
        <el-row :gutter="20">
          <el-col :span="6" v-for="org in organizations" :key="org._id">
            <el-card class="org-card card-hover" shadow="hover" @click="goDetail(org._id)">
              <div class="org-logo">
                <el-avatar :size="80" class="org-avatar">
                  {{ org.name?.charAt(0) || '组' }}
                </el-avatar>
              </div>
              <h3 class="org-name">{{ org.name }}</h3>
              <p class="org-desc">{{ truncate(org.description, 60) }}</p>
              <div class="org-meta">
                <span class="meta-item">
                  <el-icon><Location /></el-icon>
                  {{ truncate(org.address, 12) }}
                </span>
              </div>
              <div class="org-stats">
                <span class="stat-item">
                  <strong>{{ org.totalActivities || 0 }}</strong> 活动
                </span>
                <span class="stat-item">
                  <strong>{{ org.totalVolunteers || 0 }}</strong> 志愿者
                </span>
              </div>
              <el-tag :type="getStatusType(org.status)" size="small" style="margin-top: 10px;">
                {{ getStatusText(org.status) }}
              </el-tag>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <div class="empty-state" v-if="!loading && organizations.length === 0">
        <el-empty description="暂无公益组织" />
      </div>

      <div class="pagination-section" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[12, 24, 48]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import request from '@/utils/request'
import { Search, Plus, Location } from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const organizations = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(12)
const searchKeyword = ref('')

const goDetail = (id) => {
  router.push(`/organizations/${id}`)
}

const goRegister = () => {
  router.push('/org/register')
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

const truncate = (text, length) => {
  if (!text) return ''
  if (text.length <= length) return text
  return text.substring(0, length) + '...'
}

const fetchOrganizations = async () => {
  loading.value = true
  try {
    let url = `/organizations?page=${currentPage.value}&limit=${pageSize.value}`
    if (searchKeyword.value) {
      url += `&search=${encodeURIComponent(searchKeyword.value)}`
    }
    
    const res = await request.get(url)
    organizations.value = res.organizations || []
    total.value = res.total || 0
  } catch (error) {
    organizations.value = [
      {
        _id: '1',
        name: '阳光志愿者协会',
        description: '致力于社区服务和公益事业的志愿者组织，常年组织各类敬老、环保、教育等公益活动。',
        address: '北京市朝阳区',
        status: 'approved',
        totalActivities: 25,
        totalVolunteers: 120
      },
      {
        _id: '2',
        name: '爱心基金会',
        description: '专注于贫困地区儿童教育援助，为山区学校捐赠物资、提供支教服务。',
        address: '北京市海淀区',
        status: 'approved',
        totalActivities: 18,
        totalVolunteers: 89
      },
      {
        _id: '3',
        name: '绿色环保联盟',
        description: '致力于环境保护和生态建设，组织植树造林、垃圾分类宣传等活动。',
        address: '北京市西城区',
        status: 'approved',
        totalActivities: 15,
        totalVolunteers: 67
      },
      {
        _id: '4',
        name: '医疗救助队',
        description: '提供医疗志愿服务和健康检查，关注弱势群体的健康需求。',
        address: '北京市东城区',
        status: 'approved',
        totalActivities: 12,
        totalVolunteers: 45
      }
    ]
    total.value = 4
  } finally {
    loading.value = false
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  fetchOrganizations()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  fetchOrganizations()
}

onMounted(() => {
  fetchOrganizations()
})
</script>

<style scoped>
.organization-list-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.filter-section {
  display: flex;
  align-items: center;
  margin-bottom: 30px;
  flex-wrap: wrap;
  gap: 15px;
}

.organization-grid {
  margin-bottom: 30px;
}

.org-card {
  margin-bottom: 20px;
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
  font-size: 32px;
}

.org-name {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 10px 0;
}

.org-desc {
  font-size: 13px;
  color: #606266;
  margin: 0 0 12px 0;
  line-height: 1.6;
  height: 42px;
  overflow: hidden;
}

.org-meta {
  display: flex;
  justify-content: center;
  margin-bottom: 12px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #909399;
}

.org-stats {
  display: flex;
  justify-content: center;
  gap: 20px;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
  font-size: 13px;
  color: #606266;
}

.stat-item strong {
  color: #409eff;
  font-size: 18px;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.pagination-section {
  display: flex;
  justify-content: center;
  margin-top: 30px;
}
</style>
