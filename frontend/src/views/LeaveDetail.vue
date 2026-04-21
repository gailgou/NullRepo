<template>
  <div class="leave-detail-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <el-button link @click="$router.back()">
            <el-icon><ArrowLeft /></el-icon>
            返回
          </el-button>
          <span>请假申请详情</span>
          <span></span>
        </div>
      </template>
      
      <el-descriptions :column="2" border v-loading="loading">
        <el-descriptions-item label="申请编号">
          {{ leave._id }}
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(leave.status)" size="large">
            {{ getStatusText(leave.status) }}
          </el-tag>
        </el-descriptions-item>
        
        <el-descriptions-item label="申请人">
          {{ leave.student?.name || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="学号">
          {{ leave.student?.studentId || '-' }}
        </el-descriptions-item>
        
        <el-descriptions-item label="班级">
          {{ leave.class?.name || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="请假类型">
          {{ leave.type }}
        </el-descriptions-item>
        
        <el-descriptions-item label="开始日期">
          {{ formatDate(leave.startDate) }}
        </el-descriptions-item>
        <el-descriptions-item label="结束日期">
          {{ formatDate(leave.endDate) }}
        </el-descriptions-item>
        
        <el-descriptions-item label="请假时长">
          {{ leave.duration?.value }} {{ leave.duration?.type }}
        </el-descriptions-item>
        <el-descriptions-item label="申请时间">
          {{ formatDateTime(leave.createdAt) }}
        </el-descriptions-item>
        
        <el-descriptions-item label="请假原因" :span="2">
          {{ leave.reason }}
        </el-descriptions-item>
        
        <template v-if="leave.teacher">
          <el-descriptions-item label="审批教师">
            {{ leave.teacher?.name || '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="审批时间">
            {{ formatDateTime(leave.updatedAt) }}
          </el-descriptions-item>
          
          <el-descriptions-item label="审批意见" :span="2">
            {{ leave.comment || '无' }}
          </el-descriptions-item>
        </template>
      </el-descriptions>
      
      <div class="action-buttons" v-if="isTeacher && leave.status === 'pending'">
        <el-button type="success" size="large" @click="approveLeave">
          <el-icon><CircleCheck /></el-icon>
          批准
        </el-button>
        <el-button type="danger" size="large" @click="showRejectDialog = true">
          <el-icon><CircleClose /></el-icon>
          驳回
        </el-button>
      </div>
    </el-card>
    
    <el-card style="margin-top: 20px">
      <template #header>
        <span>操作日志</span>
      </template>
      
      <el-timeline>
        <el-timeline-item
          v-for="(log, index) in leave.operationLogs"
          :key="index"
          :timestamp="formatDateTime(log.timestamp)"
          placement="top"
        >
          <el-card shadow="never">
            <h4>{{ log.action }}</h4>
            <p style="margin-top: 8px; color: #909399">
              操作人: {{ log.operator?.name || '-' }}
            </p>
            <p v-if="log.details" style="margin-top: 8px">
              {{ log.details }}
            </p>
          </el-card>
        </el-timeline-item>
        
        <el-timeline-item
          :timestamp="formatDateTime(leave.createdAt)"
          placement="top"
          type="primary"
        >
          <el-card shadow="never">
            <h4>提交请假申请</h4>
          </el-card>
        </el-timeline-item>
      </el-timeline>
    </el-card>
    
    <el-dialog
      v-model="showRejectDialog"
      title="驳回请假申请"
      width="450px"
    >
      <el-form label-width="80px">
        <el-form-item label="驳回原因">
          <el-input
            v-model="rejectComment"
            type="textarea"
            :rows="4"
            placeholder="请输入驳回原因"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showRejectDialog = false">取消</el-button>
        <el-button type="danger" :loading="rejectLoading" @click="confirmReject">
          确认驳回
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { leaveApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import dayjs from 'dayjs'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const isTeacher = computed(() => userStore.isTeacher)

const loading = ref(false)
const leave = ref({})
const showRejectDialog = ref(false)
const rejectLoading = ref(false)
const rejectComment = ref('')

const formatDate = (date) => {
  return date ? dayjs(date).format('YYYY-MM-DD') : '-'
}

const formatDateTime = (date) => {
  return date ? dayjs(date).format('YYYY-MM-DD HH:mm') : '-'
}

const getStatusType = (status) => {
  const types = {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger'
  }
  return types[status] || ''
}

const getStatusText = (status) => {
  const texts = {
    pending: '待审批',
    approved: '已批准',
    rejected: '已驳回'
  }
  return texts[status] || status
}

const loadLeaveDetail = async () => {
  loading.value = true
  try {
    const response = await leaveApi.getById(route.params.id)
    leave.value = response.data.application || {}
  } catch (error) {
    console.error('加载请假详情失败:', error)
    ElMessage.error('加载请假详情失败')
  } finally {
    loading.value = false
  }
}

const approveLeave = async () => {
  try {
    await ElMessageBox.confirm('确定要批准该请假申请吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    })
    
    await leaveApi.approve(leave.value._id, {})
    ElMessage.success('批准成功')
    loadLeaveDetail()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.message || '操作失败')
    }
  }
}

const confirmReject = async () => {
  if (!rejectComment.value) {
    ElMessage.warning('请输入驳回原因')
    return
  }
  
  rejectLoading.value = true
  try {
    await leaveApi.reject(leave.value._id, { comment: rejectComment.value })
    ElMessage.success('驳回成功')
    showRejectDialog.value = false
    loadLeaveDetail()
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '操作失败')
  } finally {
    rejectLoading.value = false
  }
}

onMounted(() => {
  loadLeaveDetail()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.action-buttons {
  margin-top: 20px;
  display: flex;
  gap: 15px;
  justify-content: flex-end;
}
</style>
