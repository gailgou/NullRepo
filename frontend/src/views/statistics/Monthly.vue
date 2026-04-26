<template>
  <div class="monthly">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>月度考勤统计</span>
          <div class="date-selectors">
            <el-select v-model="selectedYear" placeholder="选择年份" @change="loadData" style="width: 120px">
              <el-option
                v-for="year in yearOptions"
                :key="year"
                :label="year + '年'"
                :value="year"
              />
            </el-select>
            <el-select v-model="selectedMonth" placeholder="选择月份" @change="loadData" style="width: 100px; margin-left: 10px">
              <el-option
                v-for="month in monthOptions"
                :key="month"
                :label="month + '月'"
                :value="month"
              />
            </el-select>
          </div>
        </div>
      </template>

      <el-row :gutter="20" class="summary-row">
        <el-col :span="24">
          <el-card class="summary-card">
            <h4>月度汇总</h4>
            <el-row :gutter="30">
              <el-col :span="4">
                <div class="summary-item">
                  <div class="summary-value">{{ statistics?.summary?.totalEmployees || 0 }}</div>
                  <div class="summary-label">员工总数</div>
                </div>
              </el-col>
              <el-col :span="4">
                <div class="summary-item">
                  <div class="summary-value text-success">{{ statistics?.summary?.totalPresentDays || 0 }}</div>
                  <div class="summary-label">总出勤天数</div>
                </div>
              </el-col>
              <el-col :span="4">
                <div class="summary-item">
                  <div class="summary-value text-warning">{{ statistics?.summary?.totalLateDays || 0 }}</div>
                  <div class="summary-label">总迟到天数</div>
                </div>
              </el-col>
              <el-col :span="4">
                <div class="summary-item">
                  <div class="summary-value text-warning">{{ statistics?.summary?.totalEarlyLeaveDays || 0 }}</div>
                  <div class="summary-label">总早退天数</div>
                </div>
              </el-col>
              <el-col :span="4">
                <div class="summary-item">
                  <div class="summary-value text-danger">{{ statistics?.summary?.totalAbsentDays || 0 }}</div>
                  <div class="summary-label">总缺勤天数</div>
                </div>
              </el-col>
              <el-col :span="4">
                <div class="summary-item">
                  <div class="summary-value text-info">{{ statistics?.summary?.totalHalfDays || 0 }}</div>
                  <div class="summary-label">总半天考勤</div>
                </div>
              </el-col>
            </el-row>
          </el-card>
        </el-col>
      </el-row>

      <el-divider content-position="left">员工考勤统计</el-divider>

      <el-table :data="employeeStats" style="width: 100%" v-loading="loading">
        <el-table-column prop="name" label="姓名" width="120" />
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="department" label="部门" width="150" />
        <el-table-column prop="present" label="出勤" width="100" align="center">
          <template #default="scope">
            <span class="text-success">{{ scope.row.present || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="late" label="迟到" width="100" align="center">
          <template #default="scope">
            <span class="text-warning">{{ scope.row.late || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="earlyLeave" label="早退" width="100" align="center">
          <template #default="scope">
            <span class="text-warning">{{ scope.row.earlyLeave || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="absent" label="缺勤" width="100" align="center">
          <template #default="scope">
            <span class="text-danger">{{ scope.row.absent || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="halfDay" label="半天" width="100" align="center">
          <template #default="scope">
            <span class="text-info">{{ scope.row.halfDay || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="totalWorkHours" label="总工作时长" width="130" align="center">
          <template #default="scope">
            {{ scope.row.totalWorkHours ? scope.row.totalWorkHours.toFixed(1) + ' 小时' : '-' }}
          </template>
        </el-table-column>
      </el-table>

      <el-divider content-position="left">每日考勤趋势</el-divider>

      <el-table :data="dailyStats" style="width: 100%">
        <el-table-column prop="date" label="日期" width="120">
          <template #default="scope">
            {{ formatDate(scope.row.date) }}
          </template>
        </el-table-column>
        <el-table-column prop="present" label="出勤" width="100" align="center">
          <template #default="scope">
            <span class="text-success">{{ scope.row.present || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="late" label="迟到" width="100" align="center">
          <template #default="scope">
            <span class="text-warning">{{ scope.row.late || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="earlyLeave" label="早退" width="100" align="center">
          <template #default="scope">
            <span class="text-warning">{{ scope.row.earlyLeave || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="absent" label="缺勤" width="100" align="center">
          <template #default="scope">
            <span class="text-danger">{{ scope.row.absent || 0 }}</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import dayjs from 'dayjs'
import { statisticsApi } from '@/api'

const loading = ref(false)
const statistics = ref(null)
const employeeStats = ref([])
const dailyStats = ref([])

const currentDate = new Date()
const selectedYear = ref(currentDate.getFullYear())
const selectedMonth = ref(currentDate.getMonth() + 1)

const yearOptions = computed(() => {
  const years = []
  const currentYear = currentDate.getFullYear()
  for (let i = currentYear - 5; i <= currentYear; i++) {
    years.push(i)
  }
  return years
})

const monthOptions = computed(() => {
  return [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
})

const formatDate = (date) => {
  return dayjs(date).format('YYYY-MM-DD')
}

const loadData = async () => {
  loading.value = true
  try {
    const params = {
      year: selectedYear.value,
      month: selectedMonth.value
    }

    const res = await statisticsApi.getMonthly(params)
    statistics.value = res.statistics
    employeeStats.value = res.statistics?.employeeStatistics || []
    dailyStats.value = res.statistics?.dailyStatistics || []
  } catch (error) {
    console.error('Load monthly statistics error:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.monthly {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.date-selectors {
  display: flex;
  align-items: center;
}

.summary-row {
  margin-bottom: 20px;
}

.summary-card h4 {
  margin: 0 0 15px 0;
  color: #303133;
  font-size: 16px;
}

.summary-item {
  text-align: center;
}

.summary-value {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 5px;
}

.summary-label {
  font-size: 14px;
  color: #909399;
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
</style>
