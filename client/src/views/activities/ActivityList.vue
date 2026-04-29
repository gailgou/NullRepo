<template>
  <div class="activity-list-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">公益活动</h1>
        <p class="page-desc">浏览和参与各类公益活动</p>
      </div>
      
      <div class="filter-section">
        <el-input 
          v-model="searchKeyword" 
          placeholder="搜索活动名称或描述" 
          style="width: 300px; margin-right: 15px;"
          clearable
          @clear="fetchActivities"
          @keyup.enter="fetchActivities"
        >
          <template #append>
            <el-button @click="fetchActivities" :icon="Search" />
          </template>
        </el-input>
        <el-select v-model="filterCategory" placeholder="活动类别" clearable style="width: 150px; margin-right: 15px;" @change="fetchActivities">
          <el-option label="敬老关爱" value="敬老关爱" />
          <el-option label="环境保护" value="环境保护" />
          <el-option label="教育援助" value="教育援助" />
          <el-option label="医疗救助" value="医疗救助" />
          <el-option label="社区服务" value="社区服务" />
        </el-select>
        <el-select v-model="filterStatus" placeholder="活动状态" clearable style="width: 150px;" @change="fetchActivities">
          <el-option label="招募中" value="recruiting" />
          <el-option label="进行中" value="ongoing" />
          <el-option label="已结束" value="completed" />
        </el-select>
      </div>

      <div class="activity-grid" v-loading="loading">
        <el-row :gutter="20">
          <el-col :span="8" v-for="activity in activities" :key="activity._id">
            <el-card class="activity-card card-hover" shadow="hover">
              <template #header>
                <div class="card-header">
                  <el-tag :type="getStatusType(activity.status)">{{ getStatusText(activity.status) }}</el-tag>
                  <span class="category">{{ activity.category }}</span>
                </div>
              </template>
              <h3 class="activity-title" @click="goDetail(activity._id)">{{ activity.title }}</h3>
              <p class="activity-desc">{{ truncate(activity.description, 80) }}</p>
              <div class="activity-meta">
                <span class="meta-item">
                  <el-icon><Location /></el-icon>
                  {{ truncate(activity.location, 15) }}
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
              <div class="card-footer">
                <span>{{ activity.currentParticipants }}/{{ activity.maxParticipants }} 人已报名</span>
                <el-button type="primary" text @click="goDetail(activity._id)">
                  查看详情
                  <el-icon><ArrowRight /></el-icon>
                </el-button>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <div class="empty-state" v-if="!loading && activities.length === 0">
        <el-empty description="暂无活动数据" />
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
import request from '@/utils/request'
import { 
  Search, 
  Location, 
  Calendar, 
  ArrowRight 
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()

const loading = ref(false)
const activities = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(12)
const searchKeyword = ref('')
const filterCategory = ref('')
const filterStatus = ref('')

const goDetail = (id) => {
  router.push(`/activities/${id}`)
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

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`
}

const truncate = (text, length) => {
  if (!text) return ''
  if (text.length <= length) return text
  return text.substring(0, length) + '...'
}

const fetchActivities = async () => {
  loading.value = true
  try {
    let url = `/activities?page=${currentPage.value}&limit=${pageSize.value}`
    if (searchKeyword.value) {
      url += `&search=${encodeURIComponent(searchKeyword.value)}`
    }
    if (filterCategory.value) {
      url += `&category=${encodeURIComponent(filterCategory.value)}`
    }
    if (filterStatus.value) {
      url += `&status=${filterStatus.value}`
    }
    
    const res = await request.get(url)
    activities.value = res.activities || []
    total.value = res.total || 0
  } catch (error) {
    activities.value = [
      {
        _id: '1',
        title: '敬老院关爱活动',
        description: '前往阳光敬老院看望老人，陪伴聊天、帮忙打扫卫生、表演节目等，给老人们送去温暖和关怀。',
        category: '敬老关爱',
        location: '北京市朝阳区阳光敬老院',
        startDate: new Date(),
        status: 'recruiting',
        currentParticipants: 12,
        maxParticipants: 20
      },
      {
        _id: '2',
        title: '社区环境清洁日',
        description: '组织志愿者对社区公共区域进行清洁打扫，清除卫生死角，宣传环保知识，共建美好家园。',
        category: '环境保护',
        location: '北京市朝阳区阳光社区',
        startDate: new Date(),
        status: 'recruiting',
        currentParticipants: 8,
        maxParticipants: 30
      },
      {
        _id: '3',
        title: '贫困山区支教活动',
        description: '前往云南省贫困山区小学进行为期一周的支教活动，为孩子们带去知识和欢乐。',
        category: '教育援助',
        location: '云南省丽江市宁蒗县',
        startDate: new Date(),
        status: 'recruiting',
        currentParticipants: 5,
        maxParticipants: 15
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
.activity-list-page {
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

.activity-grid {
  margin-bottom: 30px;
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

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #ebeef5;
  color: #909399;
  font-size: 13px;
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
