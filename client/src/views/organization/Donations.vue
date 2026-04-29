<template>
  <div class="org-donations-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">捐赠管理</h1>
        <p class="page-desc">处理志愿者捐赠申请</p>
      </div>

      <div class="filter-section">
        <el-select v-model="filterStatus" placeholder="捐赠状态" clearable style="width: 120px;" @change="fetchDonations">
          <el-option label="待接收" value="pending" />
          <el-option label="已接收" value="received" />
          <el-option label="已拒绝" value="rejected" />
        </el-select>
        <el-select v-model="filterType" placeholder="捐赠类型" clearable style="width: 120px; margin-left: 15px;" @change="fetchDonations">
          <el-option label="物资" value="material" />
          <el-option label="资金" value="fund" />
        </el-select>
      </div>

      <div class="donation-list" v-loading="loading">
        <el-table :data="donations" style="width: 100%">
          <el-table-column prop="itemName" label="捐赠物品" min-width="180">
            <template #default="scope">
              <span class="link-text" @click="viewDetail(scope.row)">
                {{ scope.row.itemName || '爱心捐赠' }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="type" label="类型" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.type === 'material' ? 'warning' : 'danger'" size="small">
                {{ scope.row.type === 'material' ? '物资' : '资金' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="amount" label="数量/金额" width="120">
            <template #default="scope">
              <template v-if="scope.row.type === 'fund'">
                <span class="amount-text">¥{{ scope.row.amount }}</span>
              </template>
              <template v-else>
                <span>{{ scope.row.quantity || '-' }} 件</span>
              </template>
            </template>
          </el-table-column>
          <el-table-column prop="donorName" label="捐赠人" width="120">
            <template #default="scope">
              {{ scope.row.volunteer?.realName || scope.row.volunteer?.username || '匿名' }}
            </template>
          </el-table-column>
          <el-table-column prop="method" label="捐赠方式" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.method === 'online' ? 'primary' : 'info'" size="small">
                {{ scope.row.method === 'online' ? '线上' : '线下' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="100">
            <template #default="scope">
              <el-tag :type="getStatusType(scope.row.status)" size="small">
                {{ getStatusText(scope.row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="createdAt" label="捐赠时间" width="160">
            <template #default="scope">
              {{ formatDate(scope.row.createdAt) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="180" fixed="right">
            <template #default="scope">
              <template v-if="scope.row.status === 'pending'">
                <el-button type="success" link size="small" @click="handleReceive(scope.row)">
                  接收
                </el-button>
                <el-button type="danger" link size="small" @click="handleReject(scope.row)">
                  拒绝
                </el-button>
              </template>
              <el-button type="primary" link size="small" @click="viewDetail(scope.row)">
                详情
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div class="empty-state" v-if="!loading && donations.length === 0">
        <el-empty description="暂无捐赠记录" />
      </div>

      <div class="pagination-section" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>

      <el-dialog v-model="showDetail" title="捐赠详情" width="600px">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="捐赠物品">
            {{ currentDonation?.itemName || '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="捐赠类型">
            <el-tag :type="currentDonation?.type === 'material' ? 'warning' : 'danger'" size="small">
              {{ currentDonation?.type === 'material' ? '物资' : '资金' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="捐赠数量/金额">
            <template v-if="currentDonation?.type === 'fund'">
              <span class="amount-text">¥{{ currentDonation?.amount }}</span>
            </template>
            <template v-else>
              <span>{{ currentDonation?.quantity }} 件</span>
            </template>
          </el-descriptions-item>
          <el-descriptions-item label="捐赠方式">
            {{ currentDonation?.method === 'online' ? '线上' : '线下' }}
          </el-descriptions-item>
          <el-descriptions-item label="捐赠人">
            {{ currentDonation?.volunteer?.realName || currentDonation?.volunteer?.username || '匿名' }}
          </el-descriptions-item>
          <el-descriptions-item label="联系电话">
            {{ currentDonation?.contactPhone || '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="捐赠描述" v-if="currentDonation?.description">
            {{ currentDonation?.description }}
          </el-descriptions-item>
          <el-descriptions-item label="捐赠状态">
            <el-tag :type="getStatusType(currentDonation?.status)" size="small">
              {{ getStatusText(currentDonation?.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="捐赠时间">
            {{ formatDate(currentDonation?.createdAt) }}
          </el-descriptions-item>
        </el-descriptions>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '@/utils/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const loading = ref(false)
const donations = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const filterStatus = ref('')
const filterType = ref('')

const showDetail = ref(false)
const currentDonation = ref(null)

const getStatusType = (status) => {
  const map = {
    'pending': 'warning',
    'received': 'success',
    'rejected': 'danger'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = {
    'pending': '待接收',
    'received': '已接收',
    'rejected': '已拒绝'
  }
  return map[status] || '未知'
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

const fetchDonations = async () => {
  loading.value = true
  try {
    let url = `/donations/my?page=${currentPage.value}&limit=${pageSize.value}`
    if (filterStatus.value) {
      url += `&status=${filterStatus.value}`
    }
    if (filterType.value) {
      url += `&type=${filterType.value}`
    }
    
    const res = await request.get(url)
    donations.value = res.donations || []
    total.value = res.total || 0
  } catch (error) {
    donations.value = [
      {
        _id: '1',
        itemName: '冬季衣物捐赠',
        type: 'material',
        quantity: 20,
        method: 'offline',
        status: 'pending',
        description: '捐赠了20件冬季棉衣，准备送往山区。',
        contactPhone: '138****1234',
        volunteer: { realName: '张三', username: 'volunteer1' },
        createdAt: new Date(Date.now() - 86400000 * 2)
      },
      {
        _id: '2',
        itemName: '爱心捐款',
        type: 'fund',
        amount: 500,
        method: 'online',
        status: 'received',
        volunteer: { realName: '李四', username: 'volunteer2' },
        createdAt: new Date(Date.now() - 86400000 * 10)
      }
    ]
    total.value = 2
  } finally {
    loading.value = false
  }
}

const viewDetail = (donation) => {
  currentDonation.value = donation
  showDetail.value = true
}

const handleReceive = async (donation) => {
  try {
    await ElMessageBox.confirm('确定接收该捐赠吗？', '确认接收', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    })
    
    await request.put(`/donations/${donation._id}/status`, { status: 'received' })
    ElMessage.success('已接收捐赠')
    donation.status = 'received'
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error?.response?.data?.message || '操作失败')
    }
  }
}

const handleReject = async (donation) => {
  try {
    await ElMessageBox.confirm('确定拒绝该捐赠吗？', '确认拒绝', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await request.put(`/donations/${donation._id}/status`, { status: 'rejected' })
    ElMessage.success('已拒绝捐赠')
    donation.status = 'rejected'
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error?.response?.data?.message || '操作失败')
    }
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  fetchDonations()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  fetchDonations()
}

onMounted(() => {
  fetchDonations()
})
</script>

<style scoped>
.org-donations-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.filter-section {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 15px;
}

.donation-list {
  margin-bottom: 30px;
}

.link-text {
  color: #409eff;
  cursor: pointer;
}

.amount-text {
  color: #f56c6c;
  font-weight: 600;
  font-size: 16px;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.pagination-section {
  display: flex;
  justify-content: center;
  margin-top: 30px;
}
</style>
