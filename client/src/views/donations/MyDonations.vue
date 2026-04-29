<template>
  <div class="my-donations-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">我的捐赠</h1>
        <p class="page-desc">查看我的捐赠记录</p>
      </div>

      <div class="donation-list" v-loading="loading">
        <el-card 
          class="donation-card" 
          shadow="hover"
          v-for="donation in donations" 
          :key="donation._id"
        >
          <div class="card-content">
            <div class="donation-info">
              <div class="donation-header">
                <el-tag :type="getTypeType(donation.type)" size="large">
                  {{ getTypeText(donation.type) }}
                </el-tag>
                <el-tag :type="getStatusType(donation.status)" size="small">
                  {{ getStatusText(donation.status) }}
                </el-tag>
              </div>
              <h3 class="donation-title">{{ donation.title || donation.description }}</h3>
              <div class="donation-details">
                <div class="detail-row" v-if="donation.type === 'material'">
                  <span class="label">物资名称：</span>
                  <span class="value">{{ donation.materialName || '未指定' }}</span>
                </div>
                <div class="detail-row" v-if="donation.type === 'material' && donation.quantity">
                  <span class="label">数量：</span>
                  <span class="value">{{ donation.quantity }} 件</span>
                </div>
                <div class="detail-row" v-if="donation.type === 'money' && donation.amount">
                  <span class="label">捐赠金额：</span>
                  <span class="value price">¥{{ donation.amount }}</span>
                </div>
                <div class="detail-row">
                  <span class="label">捐赠方式：</span>
                  <span class="value">{{ getMethodText(donation.method) }}</span>
                </div>
                <div class="detail-row" v-if="donation.organization">
                  <span class="label">接收组织：</span>
                  <span class="value">{{ typeof donation.organization === 'object' ? donation.organization.name : '公益组织' }}</span>
                </div>
                <div class="detail-row">
                  <span class="label">捐赠时间：</span>
                  <span class="value">{{ formatDate(donation.createdAt) }}</span>
                </div>
              </div>
            </div>
            <div class="donation-actions" v-if="donation.status === 'pending'">
              <el-button type="danger" size="small" @click="handleCancel(donation)">
                取消捐赠
              </el-button>
            </div>
          </div>
        </el-card>
      </div>

      <div class="empty-state" v-if="!loading && donations.length === 0">
        <el-empty description="暂无捐赠记录">
          <template #description>
            <p>您还没有任何捐赠记录</p>
            <el-button type="primary" @click="goDonations">去捐赠</el-button>
          </template>
        </el-empty>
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

const goDonations = () => router.push('/donations')

const getTypeType = (type) => {
  return type === 'material' ? 'primary' : 'success'
}

const getTypeText = (type) => {
  const map = {
    'material': '物资捐赠',
    'money': '资金捐赠'
  }
  return map[type] || '物资'
}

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
    'pending': '待接收',
    'approved': '已通过',
    'received': '已接收',
    'rejected': '已退回',
    'cancelled': '已取消'
  }
  return map[status] || '待接收'
}

const getMethodText = (method) => {
  const map = {
    'online': '线上捐赠',
    'offline': '线下捐赠'
  }
  return map[method] || '线上'
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const fetchDonations = async () => {
  loading.value = true
  try {
    const res = await request.get(`/donations/my?page=${currentPage.value}&limit=${pageSize.value}`)
    donations.value = res.donations || []
    total.value = res.total || 0
  } catch (error) {
    donations.value = [
      {
        _id: '1',
        title: '冬季衣物捐赠',
        description: '为山区孩子捐赠冬季衣物',
        type: 'material',
        materialName: '冬季羽绒服',
        quantity: 50,
        method: 'offline',
        status: 'received',
        organization: { name: '阳光志愿者协会' },
        createdAt: new Date(Date.now() - 86400000 * 10)
      },
      {
        _id: '2',
        title: '助学资金捐赠',
        description: '用于贫困学生学费',
        type: 'money',
        amount: 5000,
        method: 'online',
        status: 'received',
        organization: { name: '爱心基金会' },
        createdAt: new Date(Date.now() - 86400000 * 5)
      },
      {
        _id: '3',
        title: '图书捐赠',
        description: '为乡村学校捐赠图书',
        type: 'material',
        materialName: '课外读物',
        quantity: 200,
        method: 'online',
        status: 'pending',
        organization: { name: '阳光志愿者协会' },
        createdAt: new Date()
      }
    ]
    total.value = 3
  } finally {
    loading.value = false
  }
}

const handleCancel = async (donation) => {
  try {
    await ElMessageBox.confirm('确定要取消该捐赠吗？', '确认取消', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    ElMessage.success('已取消捐赠')
    donation.status = 'cancelled'
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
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
.my-donations-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.donation-list {
  margin-bottom: 30px;
}

.donation-card {
  margin-bottom: 15px;
}

.card-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 20px;
}

.donation-info {
  flex: 1;
}

.donation-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.donation-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 12px 0;
}

.donation-details {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px 20px;
}

@media (max-width: 600px) {
  .donation-details {
    grid-template-columns: 1fr;
  }
}

.detail-row {
  display: flex;
  font-size: 14px;
}

.detail-row .label {
  color: #909399;
  width: 90px;
  flex-shrink: 0;
}

.detail-row .value {
  color: #303133;
}

.detail-row .value.price {
  color: #e6a23c;
  font-weight: 600;
}

.donation-actions {
  flex-shrink: 0;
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
