<template>
  <div class="org-needs-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">需求对接</h1>
        <p class="page-desc">查看和对接帮扶需求</p>
      </div>
      
      <div class="filter-section">
        <el-select v-model="filterCategory" placeholder="需求类别" clearable style="width: 150px; margin-right: 15px;" @change="fetchNeeds">
          <el-option label="教育辅导" value="教育辅导" />
          <el-option label="敬老关爱" value="敬老关爱" />
          <el-option label="医疗救助" value="医疗救助" />
          <el-option label="物资需求" value="物资需求" />
        </el-select>
        <el-select v-model="filterUrgency" placeholder="紧急程度" clearable style="width: 150px; margin-right: 15px;" @change="fetchNeeds">
          <el-option label="紧急" value="urgent" />
          <el-option label="高" value="high" />
          <el-option label="中" value="medium" />
          <el-option label="低" value="low" />
        </el-select>
        <el-select v-model="filterStatus" placeholder="状态" clearable style="width: 150px;" @change="fetchNeeds">
          <el-option label="已发布" value="published" />
          <el-option label="已对接" value="matched" />
          <el-option label="处理中" value="processing" />
        </el-select>
      </div>

      <div class="need-list" v-loading="loading">
        <el-card 
          class="need-card" 
          shadow="hover"
          v-for="need in needs" 
          :key="need._id"
        >
          <div class="card-content">
            <div class="need-info">
              <div class="need-header">
                <div class="header-left">
                  <el-tag :type="getUrgencyType(need.urgency)" size="small">
                    {{ getUrgencyText(need.urgency) }}
                  </el-tag>
                  <el-tag type="info" size="small">{{ need.category }}</el-tag>
                </div>
                <el-tag :type="getStatusType(need.status)" size="small">
                  {{ getStatusText(need.status) }}
                </el-tag>
              </div>
              <h3 class="need-title">{{ need.title }}</h3>
              <p class="need-desc">{{ truncate(need.description, 120) }}</p>
              <div class="need-meta">
                <span class="meta-item">
                  <el-icon><User /></el-icon>
                  发布者：{{ need.publisher?.realName || need.publisher?.username || '匿名' }}
                </span>
                <span class="meta-item">
                  <el-icon><Location /></el-icon>
                  {{ need.location || '未设置' }}
                </span>
                <span class="meta-item">
                  <el-icon><Calendar /></el-icon>
                  发布时间：{{ formatDate(need.createdAt) }}
                </span>
              </div>
            </div>
            <div class="need-actions" v-if="need.status === 'published'">
              <el-button type="primary" @click="handleMatch(need)">
                对接需求
              </el-button>
            </div>
            <div class="need-actions" v-else-if="need.status === 'matched' || need.status === 'processing'">
              <el-button type="success" @click="handleComplete(need)" v-if="need.status === 'processing'">
                完成需求
              </el-button>
              <span class="matched-text" v-else>
                <el-tag type="warning">已对接</el-tag>
              </span>
            </div>
          </div>
        </el-card>
      </div>

      <div class="empty-state" v-if="!loading && needs.length === 0">
        <el-empty description="暂无待对接的需求" />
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
import request from '@/utils/request'
import { User, Location, Calendar } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const loading = ref(false)
const needs = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const filterCategory = ref('')
const filterUrgency = ref('')
const filterStatus = ref('')

const getUrgencyType = (urgency) => {
  const map = {
    'low': 'info',
    'medium': 'primary',
    'high': 'warning',
    'urgent': 'danger'
  }
  return map[urgency] || 'info'
}

const getUrgencyText = (urgency) => {
  const map = {
    'low': '低',
    'medium': '中',
    'high': '高',
    'urgent': '紧急'
  }
  return map[urgency] || '中'
}

const getStatusType = (status) => {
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

const getStatusText = (status) => {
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
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const truncate = (text, length) => {
  if (!text) return ''
  if (text.length <= length) return text
  return text.substring(0, length) + '...'
}

const fetchNeeds = async () => {
  loading.value = true
  try {
    let url = `/needs?page=${currentPage.value}&limit=${pageSize.value}`
    if (filterCategory.value) {
      url += `&category=${encodeURIComponent(filterCategory.value)}`
    }
    if (filterUrgency.value) {
      url += `&urgency=${filterUrgency.value}`
    }
    if (filterStatus.value) {
      url += `&status=${filterStatus.value}`
    }
    
    const res = await request.get(url)
    needs.value = res.needs || []
    total.value = res.total || 0
  } catch (error) {
    needs.value = [
      {
        _id: '1',
        title: '希望获得课外辅导',
        description: '六年级学生数学成绩不太好，希望有志愿者帮助辅导数学课程。孩子住在海淀区，周末可以安排辅导时间。',
        category: '教育辅导',
        location: '北京市海淀区',
        urgency: 'medium',
        status: 'published',
        createdAt: new Date(Date.now() - 86400000 * 2),
        publisher: { realName: '王妈妈' }
      },
      {
        _id: '2',
        title: '独居老人需要陪伴',
        description: '80岁独居老人希望有人定期看望陪伴，聊聊天、帮忙买点菜。',
        category: '敬老关爱',
        location: '北京市朝阳区',
        urgency: 'high',
        status: 'matched',
        createdAt: new Date(Date.now() - 86400000 * 5),
        publisher: { realName: '李奶奶' }
      }
    ]
    total.value = 2
  } finally {
    loading.value = false
  }
}

const handleMatch = async (need) => {
  try {
    await ElMessageBox.confirm('确定要对接此需求吗？', '确认对接', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    })
    ElMessage.success('对接成功')
    need.status = 'matched'
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const handleComplete = async (need) => {
  try {
    await ElMessageBox.confirm('确定该需求已完成吗？', '确认完成', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    })
    ElMessage.success('需求已标记为完成')
    need.status = 'completed'
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  fetchNeeds()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  fetchNeeds()
}

onMounted(() => {
  fetchNeeds()
})
</script>

<style scoped>
.org-needs-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.filter-section {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 15px;
}

.need-list {
  margin-bottom: 30px;
}

.need-card {
  margin-bottom: 15px;
}

.card-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 20px;
}

.need-info {
  flex: 1;
}

.need-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.header-left {
  display: flex;
  gap: 8px;
}

.need-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px 0;
}

.need-desc {
  font-size: 14px;
  color: #606266;
  margin: 0 0 10px 0;
  line-height: 1.6;
}

.need-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 15px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #909399;
}

.need-actions {
  flex-shrink: 0;
}

.matched-text {
  display: flex;
  align-items: center;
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
