<template>
  <div class="need-list-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">帮扶需求</h1>
        <p class="page-desc">发布帮扶需求，寻求公益帮助</p>
      </div>
      
      <div class="filter-section">
        <el-select v-model="filterCategory" placeholder="需求类别" clearable style="width: 150px; margin-right: 15px;" @change="fetchNeeds">
          <el-option label="教育辅导" value="教育辅导" />
          <el-option label="敬老关爱" value="敬老关爱" />
          <el-option label="医疗救助" value="医疗救助" />
          <el-option label="物资需求" value="物资需求" />
          <el-option label="其他帮助" value="其他帮助" />
        </el-select>
        <el-select v-model="filterUrgency" placeholder="紧急程度" clearable style="width: 150px; margin-right: 15px;" @change="fetchNeeds">
          <el-option label="紧急" value="urgent" />
          <el-option label="高" value="high" />
          <el-option label="中" value="medium" />
          <el-option label="低" value="low" />
        </el-select>
        <el-select v-model="filterStatus" placeholder="状态" clearable style="width: 150px; margin-right: 15px;" @change="fetchNeeds">
          <el-option label="已发布" value="published" />
          <el-option label="已对接" value="matched" />
          <el-option label="处理中" value="processing" />
          <el-option label="已完成" value="completed" />
        </el-select>
        <el-button type="primary" :icon="Plus" v-if="userStore.isLoggedIn" @click="showPublishDialog = true">
          发布需求
        </el-button>
      </div>

      <div class="need-grid" v-loading="loading">
        <el-row :gutter="20">
          <el-col :span="8" v-for="need in needs" :key="need._id">
            <el-card class="need-card card-hover" shadow="hover" @click="goDetail(need._id)">
              <template #header>
                <div class="card-header">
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
              </template>
              <h3 class="need-title">{{ need.title }}</h3>
              <p class="need-desc">{{ truncate(need.description, 70) }}</p>
              <div class="need-meta">
                <span class="meta-item">
                  <el-icon><Location /></el-icon>
                  {{ truncate(need.location, 12) }}
                </span>
                <span class="meta-item" v-if="need.deadline">
                  <el-icon><Timer /></el-icon>
                  截止：{{ formatDate(need.deadline) }}
                </span>
              </div>
              <div class="card-footer">
                <span class="publisher" v-if="need.publisher">
                  发布者：{{ typeof need.publisher === 'object' ? (need.publisher.realName || need.publisher.username) : '用户' }}
                </span>
                <span class="date">{{ formatDate(need.createdAt) }}</span>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <div class="empty-state" v-if="!loading && needs.length === 0">
        <el-empty description="暂无帮扶需求" />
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

      <el-dialog v-model="showPublishDialog" title="发布帮扶需求" width="600px">
        <el-form :model="publishForm" label-width="100px">
          <el-form-item label="需求标题">
            <el-input v-model="publishForm.title" placeholder="请简要描述您的需求" />
          </el-form-item>
          <el-form-item label="需求类别">
            <el-select v-model="publishForm.category" style="width: 100%;">
              <el-option label="教育辅导" value="教育辅导" />
              <el-option label="敬老关爱" value="敬老关爱" />
              <el-option label="医疗救助" value="医疗救助" />
              <el-option label="物资需求" value="物资需求" />
              <el-option label="其他帮助" value="其他帮助" />
            </el-select>
          </el-form-item>
          <el-form-item label="紧急程度">
            <el-radio-group v-model="publishForm.urgency">
              <el-radio value="low">低</el-radio>
              <el-radio value="medium">中</el-radio>
              <el-radio value="high">高</el-radio>
              <el-radio value="urgent">紧急</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="所在地区">
            <el-input v-model="publishForm.location" placeholder="请填写您所在的地区" />
          </el-form-item>
          <el-form-item label="截止日期">
            <el-date-picker
              v-model="publishForm.deadline"
              type="date"
              placeholder="选择截止日期"
              style="width: 100%;"
            />
          </el-form-item>
          <el-form-item label="详细描述">
            <el-input v-model="publishForm.description" type="textarea" :rows="4" placeholder="请详细描述您的需求情况" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="showPublishDialog = false">取消</el-button>
          <el-button type="primary" @click="submitNeed" :loading="submitting">发布</el-button>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import request from '@/utils/request'
import { Plus, Location, Timer } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const needs = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(12)
const filterCategory = ref('')
const filterUrgency = ref('')
const filterStatus = ref('')
const showPublishDialog = ref(false)
const submitting = ref(false)

const publishForm = ref({
  title: '',
  category: '',
  urgency: 'medium',
  location: '',
  deadline: '',
  description: ''
})

const goDetail = (id) => {
  router.push(`/needs/${id}`)
}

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
        deadline: new Date(Date.now() + 86400000 * 7),
        createdAt: new Date(),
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
        deadline: new Date(Date.now() + 86400000 * 14),
        createdAt: new Date(),
        publisher: { realName: '李奶奶' }
      },
      {
        _id: '3',
        title: '需要旧衣物捐赠',
        description: '山区小学需要冬季衣物，适合6-12岁儿童的厚外套、毛衣等。',
        category: '物资需求',
        location: '云南省大理州',
        urgency: 'urgent',
        status: 'published',
        deadline: new Date(Date.now() + 86400000 * 3),
        createdAt: new Date(),
        publisher: { realName: '张老师' }
      }
    ]
    total.value = 3
  } finally {
    loading.value = false
  }
}

const submitNeed = async () => {
  if (!userStore.isLoggedIn) {
    ElMessage.warning('请先登录')
    return
  }

  if (!publishForm.value.title || !publishForm.value.description) {
    ElMessage.warning('请填写需求标题和描述')
    return
  }

  submitting.value = true
  try {
    const data = {
      title: publishForm.value.title,
      category: publishForm.value.category,
      urgency: publishForm.value.urgency,
      location: publishForm.value.location,
      description: publishForm.value.description
    }
    if (publishForm.value.deadline) {
      data.deadline = publishForm.value.deadline
    }

    await request.post('/needs', data)
    ElMessage.success('需求发布成功')
    showPublishDialog.value = false
    fetchNeeds()
    publishForm.value = {
      title: '',
      category: '',
      urgency: 'medium',
      location: '',
      deadline: '',
      description: ''
    }
  } catch (error) {
    ElMessage.error('发布失败，请重试')
  } finally {
    submitting.value = false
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
.need-list-page {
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

.need-grid {
  margin-bottom: 30px;
}

.need-card {
  margin-bottom: 20px;
  cursor: pointer;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  display: flex;
  gap: 8px;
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
  margin: 0 0 12px 0;
  line-height: 1.6;
  height: 42px;
  overflow: hidden;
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

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
  font-size: 13px;
  color: #909399;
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
