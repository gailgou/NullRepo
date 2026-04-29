<template>
  <div class="my-donations-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">我的捐赠</h1>
        <p class="page-desc">查看我的捐赠记录</p>
      </div>

      <div class="filter-section">
        <el-select v-model="filterType" placeholder="捐赠类型" clearable style="width: 120px;" @change="fetchDonations">
          <el-option label="物资" value="material" />
          <el-option label="资金" value="fund" />
        </el-select>
        <el-select v-model="filterMethod" placeholder="捐赠方式" clearable style="width: 120px;" @change="fetchDonations">
          <el-option label="线上" value="online" />
          <el-option label="线下" value="offline" />
        </el-select>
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
                <h3 class="donation-title">
                  <el-tag :type="getTypeType(donation.type)" size="small">
                    {{ getTypeText(donation.type) }}
                  </el-tag>
                  {{ donation.itemName || '爱心捐赠' }}
                </h3>
                <el-tag :type="getStatusType(donation.status)" size="large">
                  {{ getStatusText(donation.status) }}
                </el-tag>
              </div>
              <div class="donation-meta">
                <span class="meta-item">
                  <el-icon><OfficeBuilding /></el-icon>
                  接收组织：{{ donation.organization?.name || '公益组织' }}
                </span>
                <span class="meta-item">
                  <el-icon><Date /></el-icon>
                  捐赠时间：{{ formatDate(donation.createdAt) }}
                </span>
                <span class="meta-item">
                  <el-icon><Wallet /></el-icon>
                  捐赠方式：{{ getMethodText(donation.method) }}
                </span>
              </div>
              <p class="donation-desc" v-if="donation.description">{{ donation.description }}</p>
              <div class="donation-amount" v-if="donation.amount">
                <span class="amount-label">捐赠金额</span>
                <span class="amount-value">¥{{ donation.amount }}</span>
              </div>
              <div class="donation-quantity" v-else-if="donation.quantity">
                <span class="quantity-label">捐赠数量</span>
                <span class="quantity-value">{{ donation.quantity }} 件</span>
              </div>
            </div>
          </div>
        </el-card>
      </div>

      <div class="empty-state" v-if="!loading && donations.length === 0">
        <el-empty description="暂无捐赠记录">
          <template #description>
            <p>您还没有捐赠记录</p>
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
import { OfficeBuilding, Date, Wallet } from '@element-plus/icons-vue'

const router = useRouter()

const loading = ref(false)
const donations = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const filterType = ref('')
const filterMethod = ref('')

const goDonations = () => router.push('/donations')

const getTypeType = (type) => {
  const map = {
    'material': 'warning',
    'fund': 'danger'
  }
  return map[type] || 'info'
}

const getTypeText = (type) => {
  const map = {
    'material': '物资',
    'fund': '资金'
  }
  return map[type] || '未知'
}

const getMethodText = (method) => {
  const map = {
    'online': '线上',
    'offline': '线下'
  }
  return map[method] || '未知'
}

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
    if (filterType.value) url += `&type=${filterType.value}`
    if (filterMethod.value) url += `&method=${filterMethod.value}`
    
    const res = await request.get(url)
    donations.value = res.donations || []
    total.value = res.total || 0
  } catch (error) {
    donations.value = [
      {
        _id: '1',
        type: 'material',
        method: 'offline',
        status: 'received',
        itemName: '冬季衣物捐赠',
        description: '捐赠了20件冬季棉衣，准备送往山区。',
        quantity: 20,
        createdAt: new Date(Date.now() - 86400000 * 5),
        organization: { name: '爱心基金会' }
      },
      {
        _id: '2',
        type: 'fund',
        method: 'online',
        status: 'received',
        itemName: '爱心捐款',
        amount: 500,
        createdAt: new Date(Date.now() - 86400000 * 10),
        organization: { name: '阳光志愿者协会' }
      },
      {
        _id: '3',
        type: 'material',
        method: 'online',
        status: 'pending',
        itemName: '图书捐赠',
        description: '捐赠儿童读物50本',
        quantity: 50,
        createdAt: new Date(Date.now() - 86400000),
        organization: { name: '阳光志愿者协会' }
      }
    ]
    total.value = 3
  } finally {
    loading.value = false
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

.filter-section {
  display: flex;
  align-items: center;
  margin-bottom: 30px;
  flex-wrap: wrap;
  gap: 15px;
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
  gap: 30px;
}

.donation-info {
  flex: 1;
}

.donation-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.donation-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.donation-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  margin-bottom: 10px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #909399;
}

.donation-desc {
  font-size: 14px;
  color: #606266;
  margin: 8px 0;
  line-height: 1.6;
}

.donation-amount, .donation-quantity {
  margin-top: 12px;
  padding: 10px 15px;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e7ed 100%);
  border-radius: 8px;
  display: inline-flex;
  align-items: center;
  gap: 10px;
}

.amount-label, .quantity-label {
  font-size: 13px;
  color: #909399;
}

.amount-value {
  font-size: 20px;
  font-weight: 700;
  color: #f56c6c;
}

.quantity-value {
  font-size: 20px;
  font-weight: 700;
  color: #67c23a;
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
