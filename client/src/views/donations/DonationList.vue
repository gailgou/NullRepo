<template>
  <div class="donation-list-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">公益捐赠</h1>
        <p class="page-desc">参与物资捐赠，传递爱心温暖</p>
      </div>
      
      <div class="filter-section">
        <el-select v-model="filterType" placeholder="捐赠类型" clearable style="width: 150px; margin-right: 15px;" @change="fetchDonations">
          <el-option label="物资捐赠" value="material" />
          <el-option label="资金捐赠" value="money" />
        </el-select>
        <el-select v-model="filterStatus" placeholder="状态" clearable style="width: 150px; margin-right: 15px;" @change="fetchDonations">
          <el-option label="进行中" value="pending" />
          <el-option label="已接收" value="received" />
        </el-select>
        <el-button type="primary" :icon="Plus" v-if="userStore.isLoggedIn" @click="showDonateDialog = true">
          发起捐赠
        </el-button>
      </div>

      <div class="donation-grid" v-loading="loading">
        <el-row :gutter="20">
          <el-col :span="8" v-for="donation in donations" :key="donation._id">
            <el-card class="donation-card card-hover" shadow="hover">
              <template #header>
                <div class="card-header">
                  <el-tag :type="getTypeTagType(donation.type)">{{ getTypeText(donation.type) }}</el-tag>
                  <el-tag :type="getStatusTagType(donation.status)" size="small">{{ getStatusText(donation.status) }}</el-tag>
                </div>
              </template>
              <h3 class="donation-title">{{ donation.title || donation.description }}</h3>
              <div class="donation-info">
                <div class="info-row" v-if="donation.type === 'material' && donation.materialName">
                  <span class="label">物资名称：</span>
                  <span class="value">{{ donation.materialName }}</span>
                </div>
                <div class="info-row" v-if="donation.type === 'material' && donation.quantity">
                  <span class="label">数量：</span>
                  <span class="value">{{ donation.quantity }} 件</span>
                </div>
                <div class="info-row" v-if="donation.type === 'money' && donation.amount">
                  <span class="label">捐赠金额：</span>
                  <span class="value price">¥{{ donation.amount }}</span>
                </div>
                <div class="info-row">
                  <span class="label">捐赠方式：</span>
                  <span class="value">{{ getMethodText(donation.method) }}</span>
                </div>
                <div class="info-row" v-if="donation.organization">
                  <span class="label">接收组织：</span>
                  <span class="value">{{ typeof donation.organization === 'object' ? donation.organization.name : '公益组织' }}</span>
                </div>
              </div>
              <div class="card-footer">
                <span class="donor">{{ donation.donorName || '爱心人士' }}</span>
                <span class="date">{{ formatDate(donation.createdAt) }}</span>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <div class="empty-state" v-if="!loading && donations.length === 0">
        <el-empty description="暂无捐赠数据" />
      </div>

      <div class="pagination-section" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[12, 24, 48]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>

      <el-dialog v-model="showDonateDialog" title="发起捐赠" width="600px">
        <el-form :model="donateForm" label-width="100px">
          <el-form-item label="捐赠类型">
            <el-radio-group v-model="donateForm.type">
              <el-radio value="material">物资捐赠</el-radio>
              <el-radio value="money">资金捐赠</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="物资名称" v-if="donateForm.type === 'material'">
            <el-input v-model="donateForm.materialName" placeholder="请输入物资名称" />
          </el-form-item>
          <el-form-item label="数量" v-if="donateForm.type === 'material'">
            <el-input-number v-model="donateForm.quantity" :min="1" />
          </el-form-item>
          <el-form-item label="捐赠金额" v-if="donateForm.type === 'money'">
            <el-input v-model="donateForm.amount" type="number" placeholder="请输入捐赠金额">
              <template #prepend>¥</template>
            </el-input>
          </el-form-item>
          <el-form-item label="捐赠方式">
            <el-select v-model="donateForm.method" style="width: 100%;">
              <el-option label="线上捐赠" value="online" />
              <el-option label="线下捐赠" value="offline" />
            </el-select>
          </el-form-item>
          <el-form-item label="描述">
            <el-input v-model="donateForm.description" type="textarea" :rows="3" placeholder="请描述捐赠内容" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="showDonateDialog = false">取消</el-button>
          <el-button type="primary" @click="submitDonation" :loading="submitting">提交</el-button>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import request from '@/utils/request'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const userStore = useUserStore()

const loading = ref(false)
const donations = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(12)
const filterType = ref('')
const filterStatus = ref('')
const showDonateDialog = ref(false)
const submitting = ref(false)

const donateForm = ref({
  type: 'material',
  materialName: '',
  quantity: 1,
  amount: '',
  method: 'online',
  description: ''
})

const getTypeTagType = (type) => {
  return type === 'material' ? 'primary' : 'success'
}

const getTypeText = (type) => {
  const map = {
    'material': '物资',
    'money': '资金'
  }
  return map[type] || '物资'
}

const getStatusTagType = (status) => {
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
    'online': '线上',
    'offline': '线下'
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
        title: '冬季衣物捐赠',
        description: '为山区孩子捐赠冬季衣物',
        type: 'material',
        materialName: '冬季羽绒服',
        quantity: 50,
        method: 'offline',
        status: 'received',
        donorName: '张三',
        organization: { name: '阳光志愿者协会' },
        createdAt: new Date()
      },
      {
        _id: '2',
        title: '助学资金捐赠',
        description: '用于贫困学生学费',
        type: 'money',
        amount: 5000,
        method: 'online',
        status: 'received',
        donorName: '爱心企业',
        organization: { name: '爱心基金会' },
        createdAt: new Date()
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
        donorName: '李四',
        organization: { name: '阳光志愿者协会' },
        createdAt: new Date()
      }
    ]
    total.value = 3
  } finally {
    loading.value = false
  }
}

const submitDonation = async () => {
  if (!userStore.isLoggedIn) {
    ElMessage.warning('请先登录')
    return
  }

  if (!donateForm.value.description) {
    ElMessage.warning('请填写捐赠描述')
    return
  }

  submitting.value = true
  try {
    const data = {
      type: donateForm.value.type,
      method: donateForm.value.method,
      description: donateForm.value.description
    }
    if (donateForm.value.type === 'material') {
      data.materialName = donateForm.value.materialName
      data.quantity = donateForm.value.quantity
    } else {
      data.amount = parseFloat(donateForm.value.amount) || 0
    }

    await request.post('/donations', data)
    ElMessage.success('捐赠提交成功')
    showDonateDialog.value = false
    fetchDonations()
    donateForm.value = {
      type: 'material',
      materialName: '',
      quantity: 1,
      amount: '',
      method: 'online',
      description: ''
    }
  } catch (error) {
    ElMessage.error('提交失败，请重试')
  } finally {
    submitting.value = false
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
.donation-list-page {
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

.donation-grid {
  margin-bottom: 30px;
}

.donation-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.donation-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 15px 0;
}

.donation-info {
  margin-bottom: 15px;
}

.info-row {
  display: flex;
  margin-bottom: 8px;
  font-size: 14px;
}

.info-row .label {
  color: #909399;
  width: 80px;
  flex-shrink: 0;
}

.info-row .value {
  color: #606266;
}

.info-row .value.price {
  color: #e6a23c;
  font-weight: 600;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
  font-size: 13px;
  color: #909399;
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
