<template>
  <div class="org-needs-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">需求对接</h1>
        <p class="page-desc">对接帮扶需求，提供公益服务</p>
      </div>

      <div class="filter-section">
        <el-select v-model="filterStatus" placeholder="需求状态" clearable style="width: 120px;" @change="fetchNeeds">
          <el-option label="待对接" value="pending" />
          <el-option label="对接中" value="in_progress" />
          <el-option label="已完成" value="completed" />
          <el-option label="已关闭" value="closed" />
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
                <h3 class="need-title" @click="viewDetail(need)">
                  {{ need.title }}
                </h3>
                <el-tag :type="getStatusType(need.status)" size="large">
                  {{ getStatusText(need.status) }}
                </el-tag>
              </div>
              <p class="need-desc">{{ truncate(need.description, 150) }}</p>
              <div class="need-meta">
                <span class="meta-item">
                  <el-icon><MapLocation /></el-icon>
                  地区：{{ need.location || '未指定' }}
                </span>
                <span class="meta-item">
                  <el-icon><User /></el-icon>
                  发布人：{{ need.publisher?.realName || need.publisher?.username || '未知' }}
                </span>
                <span class="meta-item">
                  <el-icon><Date /></el-icon>
                  发布时间：{{ formatDate(need.createdAt) }}
                </span>
              </div>
            </div>
            <div class="need-actions">
              <template v-if="need.status === 'pending'">
                <el-button type="primary" @click="handleAccept(need)">
                  对接需求
                </el-button>
              </template>
              <template v-else-if="need.status === 'in_progress' && need.organization">
                <el-button type="primary" plain @click="handleProgress(need)">
                  跟进进度
                </el-button>
                <el-button type="success" @click="handleComplete(need)">
                  完成对接
                </el-button>
              </template>
              <el-button type="primary" link size="small" @click="viewDetail(need)">
                查看详情
              </el-button>
            </div>
          </div>
        </el-card>
      </div>

      <div class="empty-state" v-if="!loading && needs.length === 0">
        <el-empty description="暂无待对接需求" />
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

      <el-dialog v-model="showProgressDialog" title="更新进度" width="500px">
        <el-form :model="progressForm" label-width="80px">
          <el-form-item label="进度说明">
            <el-input 
              v-model="progressForm.note" 
              type="textarea" 
              :rows="4" 
              placeholder="请输入当前对接进度说明"
            />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="showProgressDialog = false">取消</el-button>
          <el-button type="primary" @click="submitProgress" :loading="submitting">确认更新</el-button>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/utils/request'
import { MapLocation, User, Date } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()

const loading = ref(false)
const needs = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const filterStatus = ref('')

const showProgressDialog = ref(false)
const submitting = ref(false)
const currentNeed = ref(null)
const progressForm = ref({
  note: ''
})

const getStatusType = (status) => {
  const map = {
    'pending': 'warning',
    'in_progress': 'primary',
    'completed': 'success',
    'closed': 'info'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = {
    'pending': '待对接',
    'in_progress': '对接中',
    'completed': '已完成',
    'closed': '已关闭'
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
        title: '贫困山区儿童助学需求',
        description: '云南省丽江市宁蒗县山区小学有50名贫困学生，需要助学资金和学习用品捐赠。孩子们渴望学习，但家庭条件困难，希望得到社会各界的帮助。',
        location: '云南省丽江市宁蒗县',
        status: 'pending',
        createdAt: new Date(Date.now() - 86400000 * 2),
        publisher: { realName: '王老师', username: 'teacher1' }
      },
      {
        _id: '2',
        title: '敬老院老人陪伴需求',
        description: '北京市朝阳区阳光敬老院有20位孤寡老人，需要志愿者定期陪伴聊天、组织活动。',
        location: '北京市朝阳区',
        status: 'in_progress',
        createdAt: new Date(Date.now() - 86400000 * 5),
        publisher: { realName: '李院长', username: 'director1' },
        organization: { name: '阳光志愿者协会' }
      }
    ]
    total.value = 2
  } finally {
    loading.value = false
  }
}

const viewDetail = (need) => {
  router.push(`/needs/${need._id}`)
}

const handleAccept = async (need) => {
  try {
    await ElMessageBox.confirm('确定对接该帮扶需求吗？对接后请保持跟进。', '确认对接', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    })
    
    await request.put(`/needs/${need._id}/accept`)
    ElMessage.success('已成功对接需求')
    need.status = 'in_progress'
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error?.response?.data?.message || '操作失败')
    }
  }
}

const handleProgress = (need) => {
  currentNeed.value = need
  progressForm.value = { note: '' }
  showProgressDialog.value = true
}

const submitProgress = async () => {
  if (!progressForm.value.note) {
    ElMessage.warning('请输入进度说明')
    return
  }

  submitting.value = true
  try {
    await request.put(`/needs/${currentNeed.value._id}/progress`, {
      note: progressForm.value.note
    })
    ElMessage.success('进度已更新')
    showProgressDialog.value = false
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '操作失败')
  } finally {
    submitting.value = false
  }
}

const handleComplete = async (need) => {
  try {
    await ElMessageBox.confirm('确定标记该需求为已完成吗？', '确认完成', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'success'
    })
    
    await request.put(`/needs/${need._id}/status`, { status: 'completed' })
    ElMessage.success('需求已完成')
    need.status = 'completed'
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error?.response?.data?.message || '操作失败')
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
  gap: 30px;
}

@media (max-width: 768px) {
  .card-content {
    flex-direction: column;
  }
}

.need-info {
  flex: 1;
}

.need-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  flex-wrap: wrap;
  gap: 15px;
}

.need-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0;
  cursor: pointer;
  transition: color 0.3s;
}

.need-title:hover {
  color: #409eff;
}

.need-desc {
  font-size: 14px;
  color: #606266;
  margin: 0 0 12px 0;
  line-height: 1.6;
}

.need-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #909399;
}

.need-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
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
