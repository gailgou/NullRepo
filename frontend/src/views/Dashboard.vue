<template>
  <div class="dashboard">
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6" v-if="isTeacher">
        <el-card class="stat-card">
          <div class="stat-icon icon-blue">
            <el-icon size="32"><OfficeBuilding /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ dashboard.classes || 0 }}</div>
            <div class="stat-label">班级数量</div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6" v-if="isTeacher">
        <el-card class="stat-card">
          <div class="stat-icon icon-green">
            <el-icon size="32"><User /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ dashboard.totalStudents || 0 }}</div>
            <div class="stat-label">学生总数</div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6" v-if="isTeacher">
        <el-card class="stat-card">
          <div class="stat-icon icon-orange">
            <el-icon size="32"><Message /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ dashboard.pendingLeaves || 0 }}</div>
            <div class="stat-label">待审批请假</div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6" v-if="!isTeacher">
        <el-card class="stat-card">
          <div class="stat-icon icon-blue">
            <el-icon size="32"><Calendar /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ dashboard.myRecords || 0 }}</div>
            <div class="stat-label">考勤记录</div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6" v-if="!isTeacher">
        <el-card class="stat-card">
          <div class="stat-icon icon-green">
            <el-icon size="32"><TrendCharts /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ dashboard.attendanceRate || 0 }}%</div>
            <div class="stat-label">出勤率</div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6" v-if="!isTeacher">
        <el-card class="stat-card">
          <div class="stat-icon icon-orange">
            <el-icon size="32"><Message /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ dashboard.pendingLeaves || 0 }}</div>
            <div class="stat-label">待审批请假</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" class="today-row">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>今日考勤</span>
          </template>
          
          <div v-if="isTeacher" class="today-stats">
            <div class="today-item">
              <span class="today-label">总人数</span>
              <span class="today-value">{{ dashboard.today?.total || 0 }}</span>
            </div>
            <div class="today-item">
              <span class="today-label">正常</span>
              <span class="today-value text-success">{{ dashboard.today?.normal || 0 }}</span>
            </div>
            <div class="today-item">
              <span class="today-label">迟到</span>
              <span class="today-value text-warning">{{ dashboard.today?.late || 0 }}</span>
            </div>
            <div class="today-item">
              <span class="today-label">早退</span>
              <span class="today-value text-warning">{{ dashboard.today?.early_leave || 0 }}</span>
            </div>
            <div class="today-item">
              <span class="today-label">缺勤</span>
              <span class="today-value text-danger">{{ dashboard.today?.absent || 0 }}</span>
            </div>
            <div class="today-item">
              <span class="today-label">请假</span>
              <span class="today-value text-info">{{ dashboard.today?.leave || 0 }}</span>
            </div>
          </div>
          
          <div v-else class="student-today">
            <el-empty v-if="!dashboard.today?.hasRecord" description="今日暂无考勤记录">
              <el-button type="primary" @click="$router.push('/attendance')">去签到</el-button>
            </el-empty>
            
            <div v-else class="today-detail">
              <el-descriptions :column="2" border>
                <el-descriptions-item label="状态">
                  <el-tag :type="getStatusType(dashboard.today.status)">
                    {{ getStatusText(dashboard.today.status) }}
                  </el-tag>
                </el-descriptions-item>
                <el-descriptions-item label="签到时间">
                  {{ dashboard.today.checkInTime ? formatTime(dashboard.today.checkInTime) : '-' }}
                </el-descriptions-item>
                <el-descriptions-item label="签退时间">
                  {{ dashboard.today.checkOutTime ? formatTime(dashboard.today.checkOutTime) : '-' }}
                </el-descriptions-item>
              </el-descriptions>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>快捷操作</span>
          </template>
          
          <el-row :gutter="20">
            <el-col :span="8" v-if="isTeacher">
              <el-card class="action-card" shadow="hover" @click="$router.push('/classes')">
                <el-icon size="40" class="action-icon"><OfficeBuilding /></el-icon>
                <div class="action-text">班级管理</div>
              </el-card>
            </el-col>
            
            <el-col :span="8" v-if="isTeacher">
              <el-card class="action-card" shadow="hover" @click="$router.push('/students')">
                <el-icon size="40" class="action-icon"><User /></el-icon>
                <div class="action-text">学生管理</div>
              </el-card>
            </el-col>
            
            <el-col :span="8" v-if="isTeacher">
              <el-card class="action-card" shadow="hover" @click="$router.push('/leaves')">
                <el-icon size="40" class="action-icon"><Message /></el-icon>
                <div class="action-text">请假审批</div>
              </el-card>
            </el-col>
            
            <el-col :span="8" v-if="!isTeacher">
              <el-card class="action-card" shadow="hover" @click="$router.push('/attendance')">
                <el-icon size="40" class="action-icon"><Calendar /></el-icon>
                <div class="action-text">在线签到</div>
              </el-card>
            </el-col>
            
            <el-col :span="8" v-if="!isTeacher">
              <el-card class="action-card" shadow="hover" @click="showLeaveDialog = true">
                <el-icon size="40" class="action-icon"><Edit /></el-icon>
                <div class="action-text">申请请假</div>
              </el-card>
            </el-col>
            
            <el-col :span="8">
              <el-card class="action-card" shadow="hover" @click="$router.push('/statistics')">
                <el-icon size="40" class="action-icon"><DataAnalysis /></el-icon>
                <div class="action-text">考勤统计</div>
              </el-card>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>
    
    <el-dialog
      v-model="showLeaveDialog"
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
        <el-button @click="showLeaveDialog = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="submitLeave">
          提交申请
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { statisticsApi, leaveApi, classApi } from '@/api'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

const userStore = useUserStore()
const isTeacher = computed(() => userStore.isTeacher)

const dashboard = ref({})
const myClasses = ref([])
const showLeaveDialog = ref(false)
const submitLoading = ref(false)
const leaveFormRef = ref(null)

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

const loadDashboard = async () => {
  try {
    const response = await statisticsApi.getDashboard()
    dashboard.value = response.data.dashboard
  } catch (error) {
    console.error('加载仪表板数据失败:', error)
  }
}

const loadMyClasses = async () => {
  try {
    const response = await classApi.getAll()
    myClasses.value = response.data.classes || []
  } catch (error) {
    console.error('加载班级列表失败:', error)
  }
}

const getStatusType = (status) => {
  const types = {
    normal: 'success',
    late: 'warning',
    early_leave: 'warning',
    absent: 'danger',
    leave: 'info'
  }
  return types[status] || ''
}

const getStatusText = (status) => {
  const texts = {
    normal: '正常',
    late: '迟到',
    early_leave: '早退',
    absent: '缺勤',
    leave: '请假'
  }
  return texts[status] || status
}

const formatTime = (time) => {
  return dayjs(time).format('HH:mm:ss')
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
    showLeaveDialog.value = false
    leaveForm.classId = ''
    leaveForm.type = ''
    leaveForm.dateRange = []
    leaveForm.reason = ''
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '提交失败')
  } finally {
    submitLoading.value = false
  }
}

onMounted(() => {
  loadDashboard()
  if (!isTeacher.value) {
    loadMyClasses()
  }
})
</script>

<style scoped>
.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  padding: 15px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.icon-blue {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.icon-green {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}

.icon-orange {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.stat-info {
  margin-left: 15px;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.today-row {
  margin-bottom: 20px;
}

.today-stats {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
}

.today-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 80px;
}

.today-label {
  font-size: 14px;
  color: #909399;
}

.today-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
  margin-top: 5px;
}

.text-success {
  color: #67c23a;
}

.text-warning {
  color: #e6a23c;
}

.text-danger {
  color: #f56c6c;
}

.text-info {
  color: #909399;
}

.action-card {
  text-align: center;
  cursor: pointer;
}

.action-icon {
  color: #409eff;
}

.action-text {
  margin-top: 10px;
  color: #606266;
}

.student-today {
  min-height: 150px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.today-detail {
  width: 100%;
}
</style>
