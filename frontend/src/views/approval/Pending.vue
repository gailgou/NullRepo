<template>
  <div class="pending">
    <el-card>
      <template #header>
        <span>待审批补卡申请</span>
      </template>

      <el-table :data="cards" style="width: 100%" v-loading="loading">
        <el-table-column prop="date" label="日期" width="120">
          <template #default="scope">
            {{ formatDate(scope.row.date) }}
          </template>
        </el-table-column>
        <el-table-column prop="userId" label="申请人" width="120">
          <template #default="scope">
            {{ scope.row.userId?.name || '-' }}
            <br />
            <span style="color: #909399; font-size: 12px">{{ scope.row.userId?.department || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="type" label="补卡类型" width="100">
          <template #default="scope">
            {{ getTypeLabel(scope.row.type) }}
          </template>
        </el-table-column>
        <el-table-column prop="reason" label="异常原因" show-overflow-tooltip />
        <el-table-column prop="proposedClockInTime" label="申请上班时间" width="150">
          <template #default="scope">
            {{ scope.row.proposedClockInTime ? formatTime(scope.row.proposedClockInTime) : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="proposedClockOutTime" label="申请下班时间" width="150">
          <template #default="scope">
            {{ scope.row.proposedClockOutTime ? formatTime(scope.row.proposedClockOutTime) : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="申请时间" width="150">
          <template #default="scope">
            {{ formatTime(scope.row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button type="primary" link @click="viewDetail(scope.row)">
              详情
            </el-button>
            <el-button type="success" link @click="handleApprove(scope.row)">
              通过
            </el-button>
            <el-button type="danger" link @click="showRejectDialog(scope.row)">
              拒绝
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
        <el-descriptions-item label="申请人">
          {{ currentCard.userId?.name || '-' }}
          <span v-if="currentCard.userId?.department">（{{ currentCard.userId.department }}）</span>
        </el-descriptions-item>
        <el-descriptions-item label="日期">{{ formatDate(currentCard.date) }}</el-descriptions-item>
        <el-descriptions-item label="补卡类型">{{ getTypeLabel(currentCard.type) }}</el-descriptions-item>
        <el-descriptions-item label="申请上班时间">
          {{ currentCard.proposedClockInTime ? formatTime(currentCard.proposedClockInTime) : '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="申请下班时间">
          {{ currentCard.proposedClockOutTime ? formatTime(currentCard.proposedClockOutTime) : '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="异常原因">{{ currentCard.reason }}</el-descriptions-item>
        <el-descriptions-item label="申请时间">{{ formatTime(currentCard.createdAt) }}</el-descriptions-item>
        <el-descriptions-item v-if="currentCard.evidence?.length > 0" label="佐证材料">
          <div v-for="(file, index) in currentCard.evidence" :key="index">
            <a :href="file" target="_blank">
              {{ getFileName(file) }}
            </a>
          </div>
        </el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailVisible = false">取消</el-button>
        <el-button type="success" @click="handleApprove(currentCard)">通过</el-button>
        <el-button type="danger" @click="showRejectDialog(currentCard)">拒绝</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="rejectVisible" title="拒绝理由" width="400px">
      <el-input
        v-model="rejectComment"
        type="textarea"
        placeholder="请填写拒绝理由"
        :rows="3"
      />
      <template #footer>
        <el-button @click="rejectVisible = false">取消</el-button>
        <el-button type="primary" :loading="rejecting" @click="confirmReject">
          确认拒绝
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import dayjs from 'dayjs'
import { makeUpCardApi } from '@/api'

const loading = ref(false)
const cards = ref([])
const detailVisible = ref(false)
const rejectVisible = ref(false)
const currentCard = ref(null)
const rejectComment = ref('')
const rejecting = ref(false)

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

const getFileName = (path) => {
  return path.split('/').pop() || path
}

const loadData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.value.currentPage,
      limit: pagination.value.pageSize
    }

    const res = await makeUpCardApi.getPending(params)
    cards.value = res.makeUpCards || []
    pagination.value.total = res.pagination?.totalItems || 0
  } catch (error) {
    console.error('Load pending cards error:', error)
  } finally {
    loading.value = false
  }
}

const viewDetail = (card) => {
  currentCard.value = card
  detailVisible.value = true
}

const handleApprove = async (card) => {
  await ElMessageBox.confirm('确认通过该补卡申请吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })

  try {
    await makeUpCardApi.approve(card._id, {})
    ElMessage.success('审批通过')
    detailVisible.value = false
    loadData()
  } catch (error) {
    console.error('Approve error:', error)
  }
}

const showRejectDialog = (card) => {
  currentCard.value = card
  rejectComment.value = ''
  rejectVisible.value = true
}

const confirmReject = async () => {
  if (!rejectComment.value.trim()) {
    ElMessage.warning('请填写拒绝理由')
    return
  }

  rejecting.value = true
  try {
    await makeUpCardApi.reject(currentCard.value._id, {
      approvalComment: rejectComment.value
    })
    ElMessage.success('已拒绝')
    rejectVisible.value = false
    detailVisible.value = false
    loadData()
  } catch (error) {
    console.error('Reject error:', error)
  } finally {
    rejecting.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.pending {
  padding: 0;
}
</style>
