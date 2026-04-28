<template>
  <div>
    <h3 style="margin-bottom: 16px; font-size: 16px; color: #303133;">
      举报管理
    </h3>
    
    <div style="margin-bottom: 16px;">
      <el-radio-group v-model="statusFilter" size="small" @change="fetchReports">
        <el-radio-button label="all">全部</el-radio-button>
        <el-radio-button label="pending">待处理</el-radio-button>
        <el-radio-button label="handled">已处理</el-radio-button>
        <el-radio-button label="dismissed">已驳回</el-radio-button>
      </el-radio-group>
    </div>
    
    <div v-loading="loading">
      <div v-if="reports.length === 0" class="empty-container" style="min-height: 200px;">
        <p style="color: #909399;">暂无举报记录</p>
      </div>
      
      <div
        v-for="report in reports"
        :key="report.id"
        class="card"
        style="margin-bottom: 20px;"
      >
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
          <div style="display: flex; align-items: center; gap: 12px;">
            <span class="report-reason-tag">{{ getReportReasonText(report.reason) }}</span>
            <span class="status-tag" :class="report.status">
              {{ getReportStatusText(report.status) }}
            </span>
          </div>
          <span style="color: #909399; font-size: 13px;">
            {{ formatTime(report.created_at) }}
          </span>
        </div>
        
        <div v-if="report.description" style="margin-bottom: 12px; padding: 12px; background: #f9fafc; border-radius: 8px;">
          <p style="color: #606266; font-size: 13px;">
            <strong>举报说明:</strong> {{ report.description }}
          </p>
        </div>
        
        <div v-if="report.post" style="margin-bottom: 16px; padding: 16px; background: #fff0f0; border-radius: 8px; border: 1px solid #fbc4c4;">
          <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
            <span style="font-weight: 500; color: #f56c6c;">被举报内容</span>
            <span class="status-tag" :class="report.post.status">
              {{ getPostStatusText(report.post.status) }}
            </span>
          </div>
          <p style="color: #303133; line-height: 1.6;">{{ report.post.content }}</p>
        </div>
        
        <div v-if="report.status === 'pending'" style="display: flex; gap: 12px; justify-content: flex-end;">
          <el-button @click="handleDismiss(report)">
            驳回举报
          </el-button>
          <el-button type="warning" @click="showHandleDialog(report, false)">
            仅处理举报
          </el-button>
          <el-button type="danger" @click="showHandleDialog(report, true)">
            下架并处理
          </el-button>
        </div>
      </div>
      
      <div v-if="total > 0" style="margin-top: 20px; text-align: center;">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="prev, pager, next"
          @current-change="fetchReports"
        />
      </div>
    </div>
    
    <el-dialog v-model="handleDialogVisible" :title="removePost ? '下架并处理举报' : '处理举报'" width="500px">
      <el-form :model="handleForm" label-width="100px">
        <el-form-item label="处理备注">
          <el-input
            v-model="handleForm.notes"
            type="textarea"
            :rows="3"
            placeholder="请输入处理备注（可选）"
          ></el-input>
        </el-form-item>
        <el-form-item v-if="removePost" label="下架原因">
          <el-input
            v-model="handleForm.removeReason"
            type="textarea"
            :rows="2"
            placeholder="请输入下架原因"
          ></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="handleDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitHandle">
          确认处理
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getReports, handleReport } from '@/api/admin'

const loading = ref(false)
const submitting = ref(false)
const reports = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const statusFilter = ref('all')

const handleDialogVisible = ref(false)
const currentHandleReport = ref(null)
const removePost = ref(false)
const handleForm = ref({
  notes: '',
  removeReason: ''
})

const getReportReasonText = (reason) => {
  const map = {
    spam: '垃圾广告',
    violence: '暴力内容',
    hate_speech: '仇恨言论',
    explicit_content: '色情内容',
    other: '其他'
  }
  return map[reason] || reason
}

const getReportStatusText = (status) => {
  const map = {
    pending: '待处理',
    handled: '已处理',
    dismissed: '已驳回'
  }
  return map[status] || status
}

const getPostStatusText = (status) => {
  const map = {
    pending: '待审核',
    approved: '已通过',
    rejected: '已拒绝',
    removed: '已下架'
  }
  return map[status] || status
}

const formatTime = (timeStr) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  return date.toLocaleDateString('zh-CN') + ' ' + date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

const fetchReports = async () => {
  loading.value = true
  try {
    const res = await getReports({
      page: currentPage.value,
      per_page: pageSize.value,
      status: statusFilter.value === 'all' ? undefined : statusFilter.value
    })
    reports.value = res.data.reports
    total.value = res.data.total
  } catch (error) {
    console.error('获取举报列表失败:', error)
  } finally {
    loading.value = false
  }
}

const showHandleDialog = (report, shouldRemove) => {
  currentHandleReport.value = report
  removePost.value = shouldRemove
  handleForm.value = {
    notes: '',
    removeReason: ''
  }
  handleDialogVisible.value = true
}

const submitHandle = async () => {
  if (removePost.value && !handleForm.value.removeReason.trim()) {
    ElMessage.warning('请输入下架原因')
    return
  }
  
  submitting.value = true
  try {
    await handleReport(currentHandleReport.value.id, {
      action: 'handle',
      notes: handleForm.value.notes,
      remove_post: removePost.value,
      remove_reason: handleForm.value.removeReason
    })
    ElMessage.success('处理成功')
    handleDialogVisible.value = false
    fetchReports()
  } catch (error) {
    console.error('处理举报失败:', error)
  } finally {
    submitting.value = false
  }
}

const handleDismiss = async (report) => {
  submitting.value = true
  try {
    await handleReport(report.id, {
      action: 'dismiss',
      notes: '举报不成立'
    })
    ElMessage.success('已驳回举报')
    fetchReports()
  } catch (error) {
    console.error('驳回举报失败:', error)
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchReports()
})
</script>
