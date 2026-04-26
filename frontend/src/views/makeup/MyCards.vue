<template>
  <div class="my-cards">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>我的补卡申请</span>
          <el-select v-model="statusFilter" placeholder="状态筛选" @change="handleStatusChange" clearable>
            <el-option label="待审批" value="pending" />
            <el-option label="已通过" value="approved" />
            <el-option label="已拒绝" value="rejected" />
          </el-select>
        </div>
      </template>

      <el-table :data="cards" style="width: 100%" v-loading="loading">
        <el-table-column prop="date" label="日期" width="120">
          <template #default="scope">
            {{ formatDate(scope.row.date) }}
          </template>
        </el-table-column>
        <el-table-column prop="type" label="补卡类型" width="100">
          <template #default="scope">
            {{ getTypeLabel(scope.row.type) }}
          </template>
        </el-table-column>
        <el-table-column prop="reason" label="异常原因" show-overflow-tooltip />
        <el-table-column prop="proposedClockInTime" label="申请上班时间" width="180">
          <template #default="scope">
            {{ scope.row.proposedClockInTime ? formatTime(scope.row.proposedClockInTime) : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="proposedClockOutTime" label="申请下班时间" width="180">
          <template #default="scope">
            {{ scope.row.proposedClockOutTime ? formatTime(scope.row.proposedClockOutTime) : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">
              {{ getStatusLabel(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="scope">
            <el-button type="primary" link @click="viewDetail(scope.row)">
              详情
            </el-button>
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

    <el-dialog v-model="detailVisible" title="补卡申请详情" width="600px">
      <el-descriptions :column="1" border v-if="currentCard">
        <el-descriptions-item label="日期">{{ formatDate(currentCard.date) }}</el-descriptions-item>
        <el-descriptions-item label="补卡类型">{{ getTypeLabel(currentCard.type) }}</el-descriptions-item>
        <el-descriptions-item label="申请上班时间">
          {{ currentCard.proposedClockInTime ? formatTime(currentCard.proposedClockInTime) : '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="申请下班时间">
          {{ currentCard.proposedClockOutTime ? formatTime(currentCard.proposedClockOutTime) : '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="异常原因">{{ currentCard.reason }}</el-descriptions-item>
        <el-descriptions-item label="当前状态">
          <el-tag :type="getStatusType(currentCard.status)">
            {{ getStatusLabel(currentCard.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="申请时间">{{ formatTime(currentCard.createdAt) }}</el-descriptions-item>
        <el-descriptions-item v-if="currentCard.status !== 'pending'" label="审批人">
          {{ currentCard.approverId?.name || '-' }}
        </el-descriptions-item>
        <el-descriptions-item v-if="currentCard.status !== 'pending'" label="审批时间">
          {{ currentCard.approvalTime ? formatTime(currentCard.approvalTime) : '-' }}
        </el-descriptions-item>
        <el-descriptions-item v-if="currentCard.status !== 'pending'" label="审批意见">
          {{ currentCard.approvalComment || '-' }}
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import dayjs from 'dayjs'
import { makeUpCardApi } from '@/api'

const loading = ref(false)
const cards = ref([])
const statusFilter = ref('')
const detailVisible = ref(false)
const currentCard = ref(null)

const pagination = ref({
  currentPage: 1,
  pageSize: 10,
  total: 0
})

const formatDate = (date) => {
  return dayjs(date).format('YYYY-MM-DD')
}

const formatTime = (time) => {
  return dayjs(time).format('YYYY-MM-DD HH:mm:ss')
}

const getTypeLabel = (type) => {
  const labelMap = {
    clock_in: '上班打卡',
    clock_out: '下班打卡',
    both: '全天'
  }
  return labelMap[type] || type
}

const getStatusType = (status) => {
  const typeMap = {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger'
  }
  return typeMap[status] || 'info'
}

const getStatusLabel = (status) => {
  const labelMap = {
    pending: '待审批',
    approved: '已通过',
    rejected: '已拒绝'
  }
  return labelMap[status] || status
}

const handleStatusChange = () => {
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
    
    if (statusFilter.value) {
      params.status = statusFilter.value
    }

    const res = await makeUpCardApi.getMy(params)
    cards.value = res.makeUpCards || []
    pagination.value.total = res.pagination?.totalItems || 0
  } catch (error) {
    console.error('Load my makeup cards error:', error)
  } finally {
    loading.value = false
  }
}

const viewDetail = (card) => {
  currentCard.value = card
  detailVisible.value = true
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.my-cards {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
