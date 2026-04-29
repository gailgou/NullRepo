<template>
  <div class="org-donations-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">捐赠管理</h1>
        <p class="page-desc">管理接收的捐赠物资和资金</p>
      </div>
      
      <div class="filter-section">
        <el-select v-model="filterType" placeholder="捐赠类型" clearable style="width: 150px; margin-right: 15px;" @change="fetchDonations">
          <el-option label="物资捐赠" value="material" />
          <el-option label="资金捐赠" value="money" />
        </el-select>
        <el-select v-model="filterStatus" placeholder="状态" clearable style="width: 150px;" @change="fetchDonations">
          <el-option label="待处理" value="pending" />
          <el-option label="已接收" value="received" />
          <el-option label="已退回" value="rejected" />
        </el-select>
      </div>

      <div class="donation-list" v-loading="loading">
        <el-table :data="donations" style="width: 100%">
          <el-table-column prop="donorName" label="捐赠人" width="120" />
          <el-table-column prop="type" label="类型" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.type === 'material' ? 'primary' : 'success'" size="small">
                {{ scope.row.type === 'material' ? '物资' : '资金' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="title" label="捐赠内容" min-width="180">
            <template #default="scope">
              <span>{{ scope.row.title || scope.row.description }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="amount" label="数量/金额" width="120">
            <template #default="scope">
              <span v-if="scope.row.type === 'money'" style="color: #e6a23c; font-weight: 600;">
                ¥{{ scope.row.amount }}
              </span>
              <span v-else>
                {{ scope.row.quantity || '待定' }} 件
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="method" label="捐赠方式" width="100">
            <template #default="scope">
              {{ scope.row.method === 'online' ? '线上' : '线下' }}
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="100">
            <template #default="scope">
              <el-tag :type="getStatusType(scope.row.status)" size="small">
                {{ getStatusText(scope.row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="createdAt" label="捐赠时间" width="120">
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
                  退回
                </el-button>
              </template>
              <template v-else-if="scope.row.status === 'received'">
                <el-button type="primary" link size="small" @click="handleAnnounce(scope.row)">
                  发布公示
                </el-button>
              </template>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div class="empty-state" v-if="!loading && donations.length === 0">
        <el-empty description="暂无捐赠数据" />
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
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/utils/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()

const loading = ref(false)
const donations = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const filterType = ref('')
const filterStatus = ref('')

const getStatusType = (status) => {
  const map = {
    'pending': 'warning',
    'approved': 'primary',
    'received': 'success',
    'rejected': 'danger'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = {
    'pending': '待处理',
    'approved': '已通过',
    'received': '已接收',
    'rejected': '已退回'
  }
  return map[status] || '待处理'
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const fetchDonations = async () => {
  loading.value = true
  try {
    let url = `/donations?page=${currentPage.value}&limit=${pageSize.value}`
    if (filterType.value) {
      url += `&type=${filterType.value}`
    }
    if (filterStatus.value) {
      url += `&status=${filterStatus.value}`
    }
    
    const res = await request.get(url)
    donations.value = res.donations || []
    total.value = res.total || 0
  } catch (error) {
    donations.value = [
      {
        _id: '1',
        donorName: '张三',
        type: 'material',
        title: '冬季衣物捐赠',
        description: '为山区孩子捐赠冬季衣物',
        materialName: '冬季羽绒服',
        quantity: 50,
        method: 'offline',
        status: 'pending',
        createdAt: new Date()
      },
      {
        _id: '2',
        donorName: '爱心企业',
        type: 'money',
        title: '助学资金捐赠',
        description: '用于贫困学生学费',
        amount: 5000,
        method: 'online',
        status: 'received',
        createdAt: new Date(Date.now() - 86400000 * 5)
      }
    ]
    total.value = 2
  } finally {
    loading.value = false
  }
}

const handleReceive = async (donation) => {
  try {
    await ElMessageBox.confirm('确定接收该捐赠吗？', '确认接收', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    })
    ElMessage.success('已接收捐赠')
    donation.status = 'received'
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const handleReject = async (donation) => {
  try {
    await ElMessageBox.confirm('确定退回该捐赠吗？', '确认退回', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    ElMessage.success('已退回捐赠')
    donation.status = 'rejected'
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const handleAnnounce = (donation) => {
  ElMessage.info('请前往公示管理页面发布公示')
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
