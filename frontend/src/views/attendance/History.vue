<template>
  <div class="history">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>考勤历史</span>
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            @change="handleDateChange"
          />
        </div>
      </template>

      <el-table :data="attendances" style="width: 100%" v-loading="loading">
        <el-table-column prop="date" label="日期" width="120">
          <template #default="scope">
            {{ formatDate(scope.row.date) }}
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
        <el-table-column prop="workHours" label="工作时长" width="100">
          <template #default="scope">
            {{ scope.row.workHours ? scope.row.workHours.toFixed(1) + ' 小时' : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="isMakeUpCard" label="备注" width="100">
          <template #default="scope">
            <el-tag v-if="scope.row.isMakeUpCard" type="info">补卡</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.currentPage"
        v-model:page-size="pagination.pageSize"
        :page-sizes="[10, 20, 50]"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadData"
        @current-change="loadData"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import dayjs from 'dayjs'
import { attendanceApi } from '@/api'

const loading = ref(false)
const attendances = ref([])
const dateRange = ref([])

const pagination = ref({
  currentPage: 1,
  pageSize: 10,
  total: 0
})

const formatDate = (date) => {
  return dayjs(date).format('YYYY-MM-DD')
}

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
  return labelMap[status] || status
}

const handleDateChange = () => {
  pagination.value.currentPage = 1
  loadData()
}

const loadData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.value.currentPage,
      limit: pagination.value.pageSize
    }
    
    if (dateRange.value && dateRange.value.length === 2) {
      params.startDate = dateRange.value[0]
      params.endDate = dateRange.value[1]
    }

    const res = await attendanceApi.getHistory(params)
    attendances.value = res.attendances || []
    pagination.value.total = res.pagination?.totalItems || 0
  } catch (error) {
    console.error('Load attendance history error:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.history {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.text-muted {
  color: #909399;
}
</style>
