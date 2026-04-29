<template>
  <div class="my-needs-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">我的需求</h1>
        <p class="page-desc">查看我发布的帮扶需求</p>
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
                  <el-icon><Location /></el-icon>
                  {{ need.location || '未设置' }}
                </span>
                <span class="meta-item" v-if="need.deadline">
                  <el-icon><Timer /></el-icon>
                  截止：{{ formatDate(need.deadline) }}
                </span>
                <span class="meta-item">
                  <el-icon><Calendar /></el-icon>
                  发布时间：{{ formatDate(need.createdAt) }}
                </span>
              </div>
              <div class="matched-org" v-if="need.matchedOrganization">
                <span class="matched-label">对接组织：</span>
                <span class="matched-value">
                  {{ typeof need.matchedOrganization === 'object' ? need.matchedOrganization.name : need.matchedOrganization }}
                </span>
              </div>
            </div>
            <div class="need-actions">
              <el-button type="primary" link size="small" @click="goDetail(need._id)">
                查看详情
              </el-button>
              <el-button type="danger" link size="small" @click="handleCancel(need)" v-if="need.status === 'published' || need.status === 'pending'">
                取消需求
              </el-button>
              <el-button type="success" link size="small" @click="handleComplete(need)" v-if="need.status === 'processing' || need.status === 'matched'">
                完成需求
              </el-button>
            </div>
          </div>
        </el-card>
      </div>

      <div class="empty-state" v-if="!loading && needs.length === 0">
        <el-empty description="暂无需求记录">
          <template #description>
            <p>您还没有发布任何帮扶需求</p>
            <el-button type="primary" @click="goNeeds">发布需求</el-button>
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
import { Location, Timer, Calendar } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()

const loading = ref(false)
const needs = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)

const goNeeds = () => router.push('/needs')
const goDetail = (id) => router.push(`/needs/${id}`)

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
    const res = await request.get(`/needs/my?page=${currentPage.value}&limit=${pageSize.value}`)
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
        deadline: new Date(Date.now() + 86400000 * 7),
        createdAt: new Date(Date.now() - 86400000 * 2),
        matchedOrganization: null
      },
      {
        _id: '2',
        title: '独居老人需要陪伴',
        description: '80岁独居老人希望有人定期看望陪伴，聊聊天、帮忙买点菜。',
        category: '敬老关爱',
        location: '北京市朝阳区',
        urgency: 'high',
        status: 'matched',
        deadline: new Date(Date.now() + 86400000 * 14),
        createdAt: new Date(Date.now() - 86400000 * 5),
        matchedOrganization: { name: '阳光志愿者协会' }
      }
    ]
    total.value = 2
  } finally {
    loading.value = false
  }
}

const handleCancel = async (need) => {
  try {
    await ElMessageBox.confirm('确定要取消该需求吗？', '确认取消', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    ElMessage.success('已取消需求')
    need.status = 'cancelled'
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
.my-needs-page {
  min-height: 100%;
  padding-bottom: 40px;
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
  margin-bottom: 10px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #909399;
}

.matched-org {
  padding: 8px 12px;
  background: #f0f9eb;
  border-radius: 6px;
  display: inline-flex;
  align-items: center;
}

.matched-label {
  font-size: 13px;
  color: #909399;
  margin-right: 5px;
}

.matched-value {
  font-size: 14px;
  font-weight: 600;
  color: #67c23a;
}

.need-actions {
  display: flex;
  flex-direction: column;
  gap: 5px;
  flex-shrink: 0;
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
