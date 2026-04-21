<template>
  <div class="attendance-page">
    <el-row :gutter="20">
      <el-col :span="24" v-if="!isTeacher">
        <el-card>
          <template #header>
            <span>今日签到</span>
          </template>
          
          <div class="check-in-section">
            <div v-if="myClasses.length === 0">
              <el-empty description="您暂无班级信息" />
            </div>
            <div v-else>
              <el-form label-width="80px">
                <el-form-item label="选择班级">
                  <el-select v-model="selectedClassId" placeholder="请选择班级" style="width: 300px">
                    <el-option
                      v-for="cls in myClasses"
                      :key="cls._id"
                      :label="cls.name"
                      :value="cls._id"
                    />
                  </el-select>
                </el-form-item>
              </el-form>
              
              <div v-if="selectedClassId" class="check-in-actions">
                <el-button
                  type="primary"
                  size="large"
                  :loading="checkInLoading"
                  :disabled="!canCheckIn"
                  @click="handleCheckIn"
                >
                  <el-icon><CircleCheck /></el-icon>
                  签到
                </el-button>
                <el-button
                  type="success"
                  size="large"
                  :loading="checkOutLoading"
                  :disabled="!canCheckOut"
                  @click="handleCheckOut"
                >
                  <el-icon><CircleClose /></el-icon>
                  签退
                </el-button>
              </div>
              
              <el-alert
                v-if="activeDateInfo"
                :title="`今日签到时间: ${activeDateInfo.startTime} - ${activeDateInfo.endTime}`"
                type="info"
                show-icon
                style="margin-top: 20px"
              />
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>考勤记录</span>
              
              <div class="filter-actions" v-if="isTeacher">
                <el-select v-model="filter.classId" placeholder="选择班级" clearable style="width: 200px" @change="loadRecords">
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
                  @change="loadRecords"
                />
                <el-button type="primary" @click="showSetDateDialog = true">
                  设置考勤日期
                </el-button>
                <el-button 
                  type="danger" 
                  :disabled="!filter.classId" 
                  :loading="endLoading"
                  @click="endAttendance"
                >
                  结束今日签到
                </el-button>
              </div>
            </div>
          </template>
          
          <el-table :data="records" style="width: 100%" v-loading="loading" stripe>
            <el-table-column label="日期" min-width="120">
              <template #default="scope">
                {{ formatDate(scope.row.date) }}
              </template>
            </el-table-column>
            <el-table-column v-if="isTeacher" prop="student.name" label="学生姓名" min-width="100" />
            <el-table-column v-if="isTeacher" prop="student.studentId" label="学号" min-width="120" />
            <el-table-column label="班级" min-width="120">
              <template #default="scope">
                {{ scope.row.class?.name || '-' }}
              </template>
            </el-table-column>
            <el-table-column label="状态" min-width="100">
              <template #default="scope">
                <el-tag :type="getStatusType(scope.row.status)">
                  {{ getStatusText(scope.row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="签到时间" min-width="150">
              <template #default="scope">
                {{ scope.row.checkInTime ? formatDateTime(scope.row.checkInTime) : '-' }}
              </template>
            </el-table-column>
            <el-table-column label="签退时间" min-width="150">
              <template #default="scope">
                {{ scope.row.checkOutTime ? formatDateTime(scope.row.checkOutTime) : '-' }}
              </template>
            </el-table-column>
          </el-table>
          
          <el-empty v-if="records.length === 0 && !loading" description="暂无考勤记录" />
        </el-card>
      </el-col>
    </el-row>
    
    <el-dialog
      v-model="showSetDateDialog"
      title="设置考勤日期"
      width="500px"
    >
      <el-form
        ref="dateFormRef"
        :model="dateForm"
        :rules="dateRules"
        label-width="100px"
      >
        <el-form-item label="选择班级" prop="classId">
          <el-select v-model="dateForm.classId" placeholder="请选择班级" style="width: 100%">
            <el-option
              v-for="cls in classes"
              :key="cls._id"
              :label="cls.name"
              :value="cls._id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="考勤日期" prop="date">
          <el-date-picker
            v-model="dateForm.date"
            type="date"
            placeholder="选择日期"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="开始时间" prop="startTime">
          <el-time-picker
            v-model="dateForm.startTime"
            placeholder="选择开始时间"
            value-format="HH:mm"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="结束时间" prop="endTime">
          <el-time-picker
            v-model="dateForm.endTime"
            placeholder="选择结束时间"
            value-format="HH:mm"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="迟到阈值" prop="lateThreshold">
          <el-input-number
            v-model="dateForm.lateThreshold"
            :min="0"
            :max="120"
            placeholder="分钟"
            style="width: 100%"
          />
          <span style="margin-left: 10px">分钟</span>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showSetDateDialog = false">取消</el-button>
        <el-button type="primary" :loading="setDateLoading" @click="setAttendanceDate">
          设置并激活
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useUserStore } from '@/stores/user'
import { attendanceApi, classApi, studentApi } from '@/api'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

const userStore = useUserStore()
const isTeacher = computed(() => userStore.isTeacher)

const loading = ref(false)
const records = ref([])
const classes = ref([])
const myClasses = ref([])
const selectedClassId = ref('')
const checkInLoading = ref(false)
const checkOutLoading = ref(false)
const activeDateInfo = ref(null)
const todayRecords = ref([])

const showSetDateDialog = ref(false)
const setDateLoading = ref(false)
const endLoading = ref(false)
const dateFormRef = ref(null)

const filter = reactive({
  classId: ''
})
const dateRange = ref([])

const dateForm = reactive({
  classId: '',
  date: new Date(),
  startTime: '08:00',
  endTime: '17:00',
  lateThreshold: 30
})

const dateRules = {
  classId: [{ required: true, message: '请选择班级', trigger: 'change' }],
  date: [{ required: true, message: '请选择日期', trigger: 'change' }]
}

const formatDate = (date) => {
  return dayjs(date).format('YYYY-MM-DD')
}

const formatDateTime = (date) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm:ss')
}

const getStatusType = (status) => {
  const types = {
    normal: 'success',
    late: 'warning',
    early_leave: 'warning',
    absent: 'danger',
    leave: 'info',
    pending: ''
  }
  return types[status] || ''
}

const getStatusText = (status) => {
  const texts = {
    normal: '正常',
    late: '迟到',
    early_leave: '早退',
    absent: '缺勤',
    leave: '请假',
    pending: '待签到'
  }
  return texts[status] || status
}

const canCheckIn = computed(() => {
  if (!selectedClassId.value || !activeDateInfo.value) return false
  const todayRecord = todayRecords.value.find(
    r => (r.class?._id === selectedClassId.value || r.class === selectedClassId.value) && !r.checkInTime
  )
  return !!todayRecord && todayRecord.status !== 'leave'
})

const canCheckOut = computed(() => {
  if (!selectedClassId.value) return false
  const todayRecord = todayRecords.value.find(
    r => r.class?._id === selectedClassId.value && r.checkInTime && !r.checkOutTime
  )
  return !!todayRecord
})

const loadClasses = async () => {
  try {
    const response = await classApi.getAll()
    const allClasses = response.data.classes || []
    classes.value = allClasses
    
    if (!isTeacher.value) {
      const studentResponse = await studentApi.getAll()
      const allStudents = studentResponse.data.students || []
      const currentUser = userStore.user
      const myStudent = allStudents.find(s => s.user?._id === currentUser._id)
      
      if (myStudent) {
        myClasses.value = allClasses.filter(cls => cls._id === myStudent.class?._id || cls._id === myStudent.class)
      } else {
        myClasses.value = []
      }
    }
  } catch (error) {
    console.error('加载班级列表失败:', error)
  }
}

watch(selectedClassId, async (newClassId) => {
  if (!newClassId) {
    activeDateInfo.value = null
    return
  }
  
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  
  try {
    const classResponse = await classApi.getById(newClassId)
    const classData = classResponse.data.class
    if (classData && classData.attendanceDates) {
      const activeDate = classData.attendanceDates.find(
        d => {
          const date = new Date(d.date)
          date.setHours(0, 0, 0, 0)
          return date.getTime() === today.getTime() && d.isActive
        }
      )
      activeDateInfo.value = activeDate || null
    }
  } catch (error) {
    console.error('获取班级激活日期失败:', error)
    activeDateInfo.value = null
  }
})

const loadRecords = async () => {
  loading.value = true
  try {
    const params = {}
    if (filter.classId) params.classId = filter.classId
    if (dateRange.value && dateRange.value.length === 2) {
      params.startDate = dateRange.value[0]
      params.endDate = dateRange.value[1]
    }
    
    const response = await attendanceApi.getRecords(params)
    records.value = response.data.records || []
    
    const today = new Date()
    today.setHours(0, 0, 0, 0)
    todayRecords.value = records.value.filter(r => {
      const recordDate = new Date(r.date)
      recordDate.setHours(0, 0, 0, 0)
      return recordDate.getTime() === today.getTime()
    })
  } catch (error) {
    console.error('加载考勤记录失败:', error)
  } finally {
    loading.value = false
  }
}

const handleCheckIn = async () => {
  checkInLoading.value = true
  try {
    const response = await attendanceApi.checkIn({ classId: selectedClassId.value })
    ElMessage.success(response.data.message)
    loadRecords()
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '签到失败')
  } finally {
    checkInLoading.value = false
  }
}

const handleCheckOut = async () => {
  checkOutLoading.value = true
  try {
    const response = await attendanceApi.checkOut({ classId: selectedClassId.value })
    ElMessage.success(response.data.message)
    loadRecords()
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '签退失败')
  } finally {
    checkOutLoading.value = false
  }
}

const setAttendanceDate = async () => {
  const valid = await dateFormRef.value.validate().catch(() => false)
  if (!valid) return

  setDateLoading.value = true
  try {
    await attendanceApi.setDate({
      classId: dateForm.classId,
      date: dateForm.date,
      startTime: dateForm.startTime,
      endTime: dateForm.endTime,
      lateThreshold: dateForm.lateThreshold
    })
    
    await attendanceApi.activate({
      classId: dateForm.classId,
      date: dateForm.date
    })
    
    ElMessage.success('考勤日期设置并激活成功')
    showSetDateDialog.value = false
    loadRecords()
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '设置失败')
  } finally {
    setDateLoading.value = false
  }
}

const endAttendance = async () => {
  if (!filter.classId) {
    ElMessage.warning('请先选择班级')
    return
  }
  
  endLoading.value = true
  try {
    const response = await attendanceApi.end({
      classId: filter.classId,
      date: new Date()
    })
    ElMessage.success(response.data.message)
    loadRecords()
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '结束签到失败')
  } finally {
    endLoading.value = false
  }
}

onMounted(() => {
  loadClasses()
  loadRecords()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-actions {
  display: flex;
  gap: 10px;
}

.check-in-section {
  text-align: center;
  padding: 20px;
}

.check-in-actions {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-top: 20px;
}
</style>
