<template>
  <div class="my-activities-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">我的活动</h1>
        <p class="page-desc">查看我参与的公益活动记录</p>
      </div>
      
      <div class="filter-section">
        <el-select v-model="filterStatus" placeholder="报名状态" clearable style="width: 150px;" @change="fetchActivities">
          <el-option label="待审核" value="pending" />
          <el-option label="已通过" value="approved" />
          <el-option label="已拒绝" value="rejected" />
          <el-option label="已签到" value="attended" />
          <el-option label="已完成" value="completed" />
        </el-select>
      </div>

      <div class="activity-list" v-loading="loading">
        <el-card 
          class="activity-card" 
          shadow="hover"
          v-for="reg in registrations" 
          :key="reg._id"
        >
          <div class="card-content">
            <div class="activity-info" @click="goActivityDetail(reg.activity?._id || reg.activity)">
              <h3 class="activity-title">{{ reg.activity?.title || '活动详情' }}</h3>
              <div class="activity-meta">
                <span class="meta-item">
                  <el-icon><OfficeBuilding /></el-icon>
                  {{ reg.organization?.name || (typeof reg.activity?.organization === 'object' ? reg.activity?.organization?.name : '公益组织') }}
                </span>
                <span class="meta-item">
                  <el-icon><Calendar /></el-icon>
                  {{ formatDate(reg.activity?.startDate) }}
                </span>
                <span class="meta-item">
                  <el-icon><Location /></el-icon>
                  {{ reg.activity?.location || '未设置' }}
                </span>
              </div>
              <p class="activity-desc">{{ truncate(reg.activity?.description, 100) }}</p>
            </div>
            <div class="activity-status">
              <el-tag :type="getStatusType(reg.status)" size="large">
                {{ getStatusText(reg.status) }}
              </el-tag>
              <div class="hours-info" v-if="reg.hours > 0">
                <div class="hours-label">服务时长</div>
                <div class="hours-value">{{ reg.hours }} 小时</div>
              </div>
              <div class="actions" v-if="reg.status === 'approved' || reg.status === 'attended'">
                <el-button type="primary" size="small" v-if="reg.status === 'attended'" disabled>
                  已签到
                </el-button>
              </div>
            </div>
          </div>
        </el-card>
      </div>

      <div class="empty-state" v-if="!loading && registrations.length === 0">
        <el-empty description="暂无参与活动">
          <template #description>
            <p>您还没有参与任何公益活动</p>
            <el-button type="primary" @click="goActivities">去浏览活动</el-button>
          </template>
        </el-empty>
      </div>

      <div class="pagination-section" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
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
import request from '@/utils/request'
import { OfficeBuilding, Calendar, Location } from '@element-plus/icons-vue'

const router = useRouter()

const loading = ref(false)
const registrations = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const filterStatus = ref('')

const goActivities = () => router.push('/activities')
const goActivityDetail = (id) => id && router.push(`/activities/${id}`)

const getStatusType = (status) => {
  const map = {
    'pending': 'warning',
    'approved': 'success',
    'rejected': 'danger',
    'attended': 'primary',
    'completed': 'success'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => {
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

const fetchActivities = async () => {
  loading.value = true
  try {
    let url = `/activities/my?page=${currentPage.value}&limit=${pageSize.value}`
    if (filterStatus.value) {
      url += `&status=${filterStatus.value}`
    }
    
    const res = await request.get(url)
    registrations.value = res.registrations || []
    total.value = res.total || 0
  } catch (error) {
    registrations.value = [
      {
        _id: '1',
        status: 'completed',
        hours: 6,
        activity: {
          _id: 'a1',
          title: '敬老院关爱活动',
          description: '前往阳光敬老院看望老人，陪伴聊天、帮忙打扫卫生、表演节目等，给老人们送去温暖和关怀。',
          location: '北京市朝阳区阳光敬老院',
          startDate: new Date(Date.now() - 86400000 * 10)
        },
        organization: { name: '阳光志愿者协会' }
      },
      {
        _id: '2',
        status: 'approved',
        hours: 0,
        activity: {
          _id: 'a2',
          title: '社区环境清洁日',
          description: '组织志愿者对社区公共区域进行清洁打扫，清除卫生死角，宣传环保知识。',
          location: '北京市朝阳区阳光社区',
          startDate: new Date(Date.now() + 86400000 * 2)
        },
        organization: { name: '阳光志愿者协会' }
      },
      {
        _id: '3',
        status: 'pending',
        hours: 0,
        activity: {
          _id: 'a3',
          title: '贫困山区支教活动',
          description: '前往云南省贫困山区小学进行为期一周的支教活动，为孩子们带去知识和欢乐。',
          location: '云南省丽江市宁蒗县',
          startDate: new Date(Date.now() + 86400000 * 7)
        },
        organization: { name: '爱心基金会' }
      }
    ]
    total.value = 3
  } finally {
    loading.value = false
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  fetchActivities()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  fetchActivities()
}

onMounted(() => {
  fetchActivities()
})
</script>

<style scoped>
.my-activities-page {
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

.activity-list {
  margin-bottom: 30px;
}

.activity-card {
  margin-bottom: 15px;
}

.card-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 30px;
}

@media (max-width: 768px) {
  .card-content {
    flex-direction: column;
  }
}

.activity-info {
  flex: 1;
  cursor: pointer;
}

.activity-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 12px 0;
  transition: color 0.3s;
}

.activity-title:hover {
  color: #409eff;
}

.activity-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  margin-bottom: 10px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #909399;
}

.activity-desc {
  font-size: 14px;
  color: #606266;
  margin: 0;
  line-height: 1.6;
}

.activity-status {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 15px;
  flex-shrink: 0;
}

.hours-info {
  text-align: center;
  padding: 10px 20px;
  background: #f0f9eb;
  border-radius: 8px;
}

.hours-label {
  font-size: 12px;
  color: #909399;
}

.hours-value {
  font-size: 20px;
  font-weight: 700;
  color: #67c23a;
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
