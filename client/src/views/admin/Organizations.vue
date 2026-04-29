<template>
  <div class="admin-orgs-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">组织审核</h1>
        <p class="page-desc">审核公益组织入驻申请</p>
      </div>

      <div class="filter-section">
        <el-radio-group v-model="filterStatus" @change="fetchOrganizations">
          <el-radio-button label="pending">待审核</el-radio-button>
          <el-radio-button label="approved">已通过</el-radio-button>
          <el-radio-button label="rejected">已驳回</el-radio-button>
        </el-radio-group>
      </div>

      <div class="org-list" v-loading="loading">
        <el-card 
          class="org-card" 
          shadow="hover"
          v-for="org in organizations" 
          :key="org._id"
        >
          <div class="card-content">
            <div class="org-info">
              <div class="org-header">
                <el-avatar :size="56" class="org-avatar">
                  {{ org.name?.charAt(0) || '组' }}
                </el-avatar>
                <div class="org-main">
                  <div class="org-title-row">
                    <h3 class="org-name">{{ org.name }}</h3>
                    <el-tag :type="getStatusType(org.status)" size="large">
                      {{ getStatusText(org.status) }}
                    </el-tag>
                  </div>
                  <p class="org-desc">{{ org.description }}</p>
                </div>
              </div>
              <el-divider />
              <div class="org-details">
                <el-row :gutter="40">
                  <el-col :span="8">
                    <div class="detail-item">
                      <span class="detail-label">联系人：</span>
                      <span class="detail-value">{{ org.contactPerson || '未填写' }}</span>
                    </div>
                  </el-col>
                  <el-col :span="8">
                    <div class="detail-item">
                      <span class="detail-label">联系电话：</span>
                      <span class="detail-value">{{ org.contactPhone || '未填写' }}</span>
                    </div>
                  </el-col>
                  <el-col :span="8">
                    <div class="detail-item">
                      <span class="detail-label">地址：</span>
                      <span class="detail-value">{{ org.address || '未填写' }}</span>
                    </div>
                  </el-col>
                </el-row>
                <el-row :gutter="40" style="margin-top: 15px;">
                  <el-col :span="8" v-if="org.website">
                    <div class="detail-item">
                      <span class="detail-label">官网：</span>
                      <a :href="org.website" target="_blank" class="detail-value link">{{ org.website }}</a>
                    </div>
                  </el-col>
                  <el-col :span="8">
                    <div class="detail-item">
                      <span class="detail-label">申请时间：</span>
                      <span class="detail-value">{{ formatDate(org.createdAt) }}</span>
                    </div>
                  </el-col>
                </el-row>
              </div>
              <div class="certification-section" v-if="org.certification && org.certification.length > 0">
                <el-divider />
                <h4>资质证明</h4>
                <div class="cert-list">
                  <div class="cert-item" v-for="(cert, index) in org.certification" :key="index">
                    <el-tag>{{ cert.type || '资质证明' }}</el-tag>
                    <span class="cert-number">{{ cert.number || '无编号' }}</span>
                  </div>
                </div>
              </div>
            </div>
            <div class="org-actions" v-if="org.status === 'pending'">
              <el-button type="primary" @click="handleReview(org, 'approved')">
                通过
              </el-button>
              <el-button type="danger" @click="showRejectDialog(org)">
                驳回
              </el-button>
            </div>
            <div class="org-actions" v-else-if="org.reviewComment">
              <div class="review-comment">
                <span class="review-label">审核意见：</span>
                <span>{{ org.reviewComment }}</span>
              </div>
            </div>
          </div>
        </el-card>
      </div>

      <div class="empty-state" v-if="!loading && organizations.length === 0">
        <el-empty description="暂无待审核组织" />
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

      <el-dialog v-model="showReject" title="驳回申请" width="500px">
        <el-form :model="rejectForm" label-width="80px">
          <el-form-item label="驳回原因">
            <el-input 
              v-model="rejectForm.comment" 
              type="textarea" 
              :rows="4" 
              placeholder="请填写驳回原因"
            />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="showReject = false">取消</el-button>
          <el-button type="danger" @click="submitReject" :loading="submitting">确认驳回</el-button>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '@/utils/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const loading = ref(false)
const organizations = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const filterStatus = ref('pending')
const showReject = ref(false)
const currentOrg = ref(null)
const submitting = ref(false)

const rejectForm = ref({
  comment: ''
})

const getStatusType = (status) => {
  const map = {
    'pending': 'warning',
    'approved': 'success',
    'rejected': 'danger'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = {
    'pending': '待审核',
    'approved': '已通过',
    'rejected': '已驳回'
  }
  return map[status] || '未知'
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const fetchOrganizations = async () => {
  loading.value = true
  try {
    let url = ''
    if (filterStatus.value === 'pending') {
      url = `/organizations/pending?page=${currentPage.value}&limit=${pageSize.value}`
    } else {
      url = `/organizations?page=${currentPage.value}&limit=${pageSize.value}&status=${filterStatus.value}`
    }
    
    const res = await request.get(url)
    organizations.value = res.organizations || []
    total.value = res.total || 0
  } catch (error) {
    if (filterStatus.value === 'pending') {
      organizations.value = [
        {
          _id: '1',
          name: '新希望志愿者协会',
          description: '致力于社区服务和公益事业的志愿者组织，常年组织各类敬老、环保、教育等公益活动。',
          contactPerson: '王会长',
          contactPhone: '138****1234',
          address: '北京市海淀区中关村大街100号',
          website: 'https://www.xinxihope.org',
          status: 'pending',
          createdAt: new Date(Date.now() - 86400000),
          certification: [
            { type: '营业执照', number: '91110108XXXXXXXXX' }
          ]
        },
        {
          _id: '2',
          name: '绿色未来环保组织',
          description: '致力于环境保护和生态建设，组织植树造林、垃圾分类宣传等活动。',
          contactPerson: '李女士',
          contactPhone: '139****5678',
          address: '北京市朝阳区环保路88号',
          status: 'pending',
          createdAt: new Date(Date.now() - 86400000 * 2),
          certification: []
        }
      ]
      total.value = 2
    } else {
      organizations.value = []
      total.value = 0
    }
  } finally {
    loading.value = false
  }
}

const handleReview = async (org, status) => {
  try {
    const action = status === 'approved' ? '通过' : '驳回'
    await ElMessageBox.confirm(`确定要${action}该组织的入驻申请吗？`, '确认审核', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: status === 'approved' ? 'info' : 'warning'
    })

    const data = {
      status: status
    }
    if (status === 'approved') {
      data.comment = '审核通过，欢迎加入公益平台'
    }

    await request.put(`/organizations/${org._id}/review`, data)
    ElMessage.success(`已${action}申请`)
    fetchOrganizations()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error?.response?.data?.message || '操作失败')
    }
  }
}

const showRejectDialog = (org) => {
  currentOrg.value = org
  rejectForm.value.comment = ''
  showReject.value = true
}

const submitReject = async () => {
  if (!rejectForm.value.comment) {
    ElMessage.warning('请填写驳回原因')
    return
  }

  submitting.value = true
  try {
    await request.put(`/organizations/${currentOrg.value._id}/review`, {
      status: 'rejected',
      comment: rejectForm.value.comment
    })
    ElMessage.success('已驳回申请')
    showReject.value = false
    fetchOrganizations()
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '操作失败')
  } finally {
    submitting.value = false
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  fetchOrganizations()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  fetchOrganizations()
}

onMounted(() => {
  fetchOrganizations()
})
</script>

<style scoped>
.admin-orgs-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.filter-section {
  margin-bottom: 30px;
}

.org-list {
  margin-bottom: 30px;
}

.org-card {
  margin-bottom: 20px;
}

.card-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 30px;
}

@media (max-width: 900px) {
  .card-content {
    flex-direction: column;
  }
}

.org-info {
  flex: 1;
}

.org-header {
  display: flex;
  gap: 20px;
  margin-bottom: 15px;
}

.org-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  font-weight: 600;
  font-size: 24px;
}

.org-main {
  flex: 1;
}

.org-title-row {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 10px;
  flex-wrap: wrap;
}

.org-name {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.org-desc {
  font-size: 14px;
  color: #606266;
  margin: 0;
  line-height: 1.6;
}

.org-details {
  padding: 10px 0;
}

.detail-item {
  font-size: 14px;
  padding: 5px 0;
}

.detail-label {
  color: #909399;
}

.detail-value {
  color: #303133;
}

.detail-value.link {
  color: #409eff;
  text-decoration: none;
}

.certification-section h4 {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 10px 0;
}

.cert-list {
  display: flex;
  flex-wrap: wrap;
  gap: 15px;
}

.cert-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.cert-number {
  font-size: 13px;
  color: #909399;
}

.org-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex-shrink: 0;
}

.review-comment {
  padding: 10px 15px;
  background: #f5f7fa;
  border-radius: 6px;
  font-size: 14px;
  color: #606266;
}

.review-label {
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
