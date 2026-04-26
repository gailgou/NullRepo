<template>
  <div class="daily">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>每日考勤统计</span>
          <el-date-picker
            v-model="selectedDate"
            type="date"
            placeholder="选择日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            @change="loadData"
          />
        </div>
      </template>

      <el-row :gutter="20" class="stats-row">
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-icon icon-primary">
              <el-icon><User /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ statistics?.totalEmployees || 0 }}</div>
              <div class="stat-label">员工总数</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-icon icon-success">
              <el-icon><Check /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ statistics?.present || 0 }}</div>
              <div class="stat-label">正常出勤</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-icon icon-warning">
              <el-icon><Warning /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ (statistics?.late || 0) + (statistics?.earlyLeave || 0) }}</div>
              <div class="stat-label">迟到/早退</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-icon icon-danger">
              <el-icon><Close /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ statistics?.absent || 0 }}</div>
              <div class="stat-label">缺勤</div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <el-divider content-position="left">考勤详情</el-divider>

      <el-table :data="details" style="width: 100%" v-loading="loading">
        <el-table-column prop="userId.name" label="姓名" width="120">
          <template #default="scope">
            {{ scope.row.userId?.name || scope.row.name || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="userId.username" label="用户名" width="120">
          <template #default="scope">
            {{ scope.row.userId?.username || scope.row.username || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="userId.department" label="部门" width="150">
          <template #default="scope">
            {{ scope.row.userId?.department || scope.row.department || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="clockIn" label="上班打卡" width="180">
          <template #default="scope">
            <span v-if="scope.row.clockIn">
              {{ formatTime(scope.row.clockIn) }}
              <el-tag v-if="scope.row.status === 'late'" type="warning" size="small" style="margin-left: 8px">迟到</el-tag>
            </span>
            <span v-else class="text-muted">未打卡</span>
          </template>
        </el-table-column>
        <el-table-column prop="clockOut" label="下班打卡" width="180">
          <template #default="scope">
            <span v-if="scope.row.clockOut">
              {{ formatTime(scope.row.clockOut) }}
              <el-tag v-if="scope.row.status === 'early_leave'" type="danger" size="small" style="margin-left: 8px">早退</el-tag>
            </span>
            <span v-else class="text-muted">未打卡</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">
              {{ getStatusLabel(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="workHours" label="工作时长" width="120">
          <template #default="scope">
            {{ scope.row.workHours ? scope.row.workHours.toFixed(1) + ' 小时' : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="isMakeUpCard" label="备注" width="100">
          <template #default="scope">
            <el-tag v-if="scope.row.isMakeUpCard" type="info" size="small">补卡</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import dayjs from 'dayjs'
import { statisticsApi } from '@/api'

const loading = ref(false)
const selectedDate = ref(dayjs().format('YYYY-MM-DD'))
const statistics = ref(null)
const details = ref([])

const formatTime = (time) => {
  return dayjs(time).format('HH:mm:ss')
}

const getStatusType = (status) => {
  const typeMap = {
    present: 'success',
    late: 'warning',
    early_leave: 'warning',
    absent: 'danger',
    half_day: 'info'
  }
  return typeMap[status] || 'info'
}

const getStatusLabel = (status) => {
  const labelMap = {
    present: '正常',
    late: '迟到',
    early_leave: '早退',
    absent: '缺勤',
    half_day: '半天'
  }
  return labelMap[status] || status || '-'
}

const loadData = async () => {
  loading.value = true
  try {
    const params = {}
    if (selectedDate.value) {
      params.date = selectedDate.value
    }

    const res = await statisticsApi.getDaily(params)
    statistics.value = res.statistics
    details.value = res.statistics?.details || []
  } catch (error) {
    console.error('Load daily statistics error:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.daily {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  border-radius: 8px;
}

.stat-card :deep(.el-card__body) {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 20px;
}

.stat-icon {
  width: 50px;
  height: 50px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: #fff;
}

.icon-primary {
  background: linear-gradient(135deg, #409eff, #66b1ff);
}

.icon-success {
  background: linear-gradient(135deg, #67c23a, #85ce61);
}

.icon-warning {
  background: linear-gradient(135deg, #e6a23c, #ebb563);
}

.icon-danger {
  background: linear-gradient(135deg, #f56c6c, #f78989);
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.text-muted {
  color: #909399;
}
</style>
