<template>
  <div class="leaves-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>请假申请</span>
          <el-button type="primary" v-if="!isTeacher" @click="showCreateDialog = true">
            <el-icon><Plus /></el-icon>
            申请请假
          </el-button>
        </div>
      </template>
      
      <div class="filter-section">
        <el-select v-model="filter.status" placeholder="选择状态" clearable style="width: 150px" @change="loadLeaves">
          <el-option label="待审批" value="pending" />
          <el-option label="已批准" value="approved" />
          <el-option label="已驳回" value="rejected" />
        </el-select>
        <el-select v-if="isTeacher" v-model="filter.classId" placeholder="选择班级" clearable style="width: 200px" @change="loadLeaves">
          <el-option
            v-for="cls in classes"
            :key="cls._id"
            :label="cls.name"
            :value="cls._id"
          />
        </el-select>
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          style="width: 280px"
          @change="loadLeaves"
        />
      </div>
      
      <el-table :data="leaves" style="width: 100%" v-loading="loading" stripe>
        <el-table-column label="学生" min-width="100">
          <template #default="scope">
            {{ scope.row.student?.name || '-' }}
          </template>
        </el-table-column>
        <el-table-column v-if="isTeacher" label="学号" min-width="120">
          <template #default="scope">
            {{ scope.row.student?.studentId || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="班级" min-width="120">
          <template #default="scope">
            {{ scope.row.class?.name || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="type" label="类型" min-width="80" />
        <el-table-column label="日期范围" min-width="200">
          <template #default="scope">
            {{ formatDate(scope.row.startDate) }} 至 {{ formatDate(scope.row.endDate) }}
          </template>
        </el-table-column>
        <el-table-column prop="reason" label="原因" min-width="150" show-overflow-tooltip />
        <el-table-column label="状态" min-width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="审批教师" min-width="100">
          <template #default="scope">
            {{ scope.row.teacher?.name || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="创建时间" min-width="150">
          <template #default="scope">
            {{ formatDateTime(scope.row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" min-width="200" fixed="right">
          <template #default="scope">
            <el-button type="primary" link @click="viewDetail(scope.row)">
              详情
            </el-button>
            <template v-if="isTeacher && scope.row.status === 'pending'">
              <el-button type="success" link @click="approveLeave(scope.row)">
                批准
              </el-button>
              <el-button type="danger" link @click="rejectLeave(scope.row)">
                驳回
              </el-button>
            </template>
          </template>
        </el-table-column>
      </el-table>
      
      <el-empty v-if="leaves.length === 0 && !loading" description="暂无请假记录" />
    </el-card>
    
    <el-dialog
      v-model="showCreateDialog"
      title="申请请假"
      width="500px"
    >
      <el-form
        ref="leaveFormRef"
        :model="leaveForm"
        :rules="leaveRules"
        label-width="80px"
      >
        <el-form-item label="班级" prop="classId">
          <el-select v-model="leaveForm.classId" placeholder="请选择班级" style="width: 100%">
            <el-option
              v-for="cls in myClasses"
              :key="cls._id"
              :label="cls.name"
              :value="cls._id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="类型" prop="type">
          <el-select v-model="leaveForm.type" placeholder="请选择请假类型" style="width: 100%">
            <el-option label="病假" value="病假" />
            <el-option label="事假" value="事假" />
            <el-option label="公假" value="公假" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期范围">
          <el-date-picker
            v-model="leaveForm.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="原因" prop="reason">
          <el-input
            v-model="leaveForm.reason"
            type="textarea"
            :rows="4"
            placeholder="请输入请假原因"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="submitLeave">
          提交申请
        </el-button>
      </template>
    </el-dialog>
    
    <el-dialog
      v-model="showRejectDialog"
      title="驳回请假"
      width="400px"
    >
      <el-form label-width="80px">
        <el-form-item label="驳回原因">
          <el-input
            v-model="rejectComment"
            type="textarea"
            :rows="3"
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
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { leaveApi, classApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import dayjs from 'dayjs'

const router = useRouter()
const userStore = useUserStore()
const isTeacher = computed(() => userStore.isTeacher)

const loading = ref(false)
const leaves = ref([])
const classes = ref([])
const myClasses = ref([])
const showCreateDialog = ref(false)
const showRejectDialog = ref(false)
const submitLoading = ref(false)
const rejectLoading = ref(false)
const leaveFormRef = ref(null)
const currentLeave = ref(null)
const rejectComment = ref('')

const filter = reactive({
  status: '',
  classId: ''
})
const dateRange = ref([])

const leaveForm = reactive({
  classId: '',
  type: '',
  dateRange: [],
  reason: ''
})

const leaveRules = {
  classId: [{ required: true, message: '请选择班级', trigger: 'change' }],
  type: [{ required: true, message: '请选择请假类型', trigger: 'change' }],
  reason: [{ required: true, message: '请输入请假原因', trigger: 'blur' }]
}

const formatDate = (date) => {
  return dayjs(date).format('YYYY-MM-DD')
}

const formatDateTime = (date) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm')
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

const loadClasses = async () => {
  try {
    const response = await classApi.getAll()
    const allClasses = response.data.classes || []
    classes.value = allClasses
    if (!isTeacher.value) {
      myClasses.value = allClasses
    }
  } catch (error) {
    console.error('加载班级列表失败:', error)
  }
}

const loadLeaves = async () => {
  loading.value = true
  try {
    const params = {}
    if (filter.status) params.status = filter.status
    if (filter.classId) params.classId = filter.classId
    if (dateRange.value && dateRange.value.length === 2) {
      params.startDate = dateRange.value[0]
      params.endDate = dateRange.value[1]
    }
    
    const response = await leaveApi.getAll(params)
    leaves.value = response.data.applications || []
  } catch (error) {
    console.error('加载请假记录失败:', error)
  } finally {
    loading.value = false
  }
}

const viewDetail = (row) => {
  router.push(`/leaves/${row._id}`)
}

const approveLeave = async (row) => {
  try {
    await ElMessageBox.confirm('确定要批准该请假申请吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    })
    
    await leaveApi.approve(row._id, {})
    ElMessage.success('批准成功')
    loadLeaves()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.message || '操作失败')
    }
  }
}

const rejectLeave = (row) => {
  currentLeave.value = row
  rejectComment.value = ''
  showRejectDialog.value = true
}

const confirmReject = async () => {
  if (!rejectComment.value) {
    ElMessage.warning('请输入驳回原因')
    return
  }
  
  rejectLoading.value = true
  try {
    await leaveApi.reject(currentLeave.value._id, { comment: rejectComment.value })
    ElMessage.success('驳回成功')
    showRejectDialog.value = false
    loadLeaves()
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '操作失败')
  } finally {
    rejectLoading.value = false
  }
}

const submitLeave = async () => {
  const valid = await leaveFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  if (!leaveForm.dateRange || leaveForm.dateRange.length !== 2) {
    ElMessage.warning('请选择日期范围')
    return
  }
  
  submitLoading.value = true
  try {
    await leaveApi.create({
      classId: leaveForm.classId,
      type: leaveForm.type,
      startDate: leaveForm.dateRange[0],
      endDate: leaveForm.dateRange[1],
      reason: leaveForm.reason
    })
    
    ElMessage.success('请假申请提交成功')
    showCreateDialog.value = false
    leaveForm.classId = ''
    leaveForm.type = ''
    leaveForm.dateRange = []
    leaveForm.reason = ''
    loadLeaves()
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '提交失败')
  } finally {
    submitLoading.value = false
  }
}

onMounted(() => {
  loadClasses()
  loadLeaves()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-section {
  display: flex;
  gap: 10px;
  margin-bottom: 15px;
}
</style>
