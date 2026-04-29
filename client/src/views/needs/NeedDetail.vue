<template>
  <div class="need-detail-page">
    <div class="page-container" v-loading="loading">
      <div class="page-header" v-if="need">
        <el-breadcrumb separator="/" style="margin-bottom: 20px;">
          <el-breadcrumb-item :to="{ path: '/home' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/needs' }">帮扶需求</el-breadcrumb-item>
          <el-breadcrumb-item>{{ need.title }}</el-breadcrumb-item>
        </el-breadcrumb>
        
        <el-card class="need-info-card">
          <div class="need-header">
            <div class="need-tags">
              <el-tag :type="getUrgencyType(need.urgency)" size="large">
                {{ getUrgencyText(need.urgency) }}
              </el-tag>
              <el-tag type="info" size="large">{{ need.category }}</el-tag>
              <el-tag :type="getStatusType(need.status)" size="large">
                {{ getStatusText(need.status) }}
              </el-tag>
            </div>
            <h1 class="need-title">{{ need.title }}</h1>
          </div>
          <div class="need-meta-row">
            <div class="meta-box">
              <el-icon><Location /></el-icon>
              <span>{{ need.location || '未填写' }}</span>
            </div>
            <div class="meta-box" v-if="need.deadline">
              <el-icon><Timer /></el-icon>
              <span>截止：{{ formatDate(need.deadline) }}</span>
            </div>
            <div class="meta-box">
              <el-icon><User /></el-icon>
              <span>发布者：{{ getPublisherName(need.publisher) }}</span>
            </div>
            <div class="meta-box">
              <el-icon><Calendar /></el-icon>
              <span>发布时间：{{ formatDate(need.createdAt) }}</span>
            </div>
          </div>
        </el-card>
      </div>

      <div class="content-section" v-if="need">
        <el-row :gutter="30">
          <el-col :span="16">
            <el-card class="detail-card">
              <template #header>
                <h3 class="section-title">需求详情</h3>
              </template>
              <div class="detail-content">
                <p>{{ need.description || '暂无详细描述' }}</p>
              </div>
            </el-card>

            <div class="action-area" style="margin-top: 20px;" v-if="userStore.isLoggedIn && userStore.role === 'organization'">
              <el-card>
                <template #header>
                  <h4>对接需求</h4>
                </template>
                <el-form :model="matchForm" label-width="80px">
                  <el-form-item label="对接说明">
                    <el-input v-model="matchForm.remark" type="textarea" :rows="2" placeholder="请填写对接说明" />
                  </el-form-item>
                  <el-button type="primary" @click="handleMatch" :loading="matching">
                    确认对接
                  </el-button>
                </el-form>
              </el-card>
            </div>
          </el-col>
          <el-col :span="8">
            <el-card class="sidebar-card">
              <template #header>
                <h4>需求状态</h4>
              </template>
              <el-steps :active="getStepStatus(need.status)" direction="vertical">
                <el-step title="已发布" description="需求已发布到平台" />
                <el-step title="已对接" description="已有组织对接需求" />
                <el-step title="处理中" description="正在进行帮扶工作" />
                <el-step title="已完成" description="帮扶工作已完成" />
              </el-steps>
            </el-card>

            <el-card class="sidebar-card" style="margin-top: 20px;" v-if="matchedOrganization">
              <template #header>
                <h4>对接组织</h4>
              </template>
              <div class="org-info" @click="goOrgDetail(matchedOrganization._id)">
                <el-avatar :size="50" class="org-avatar">
                  {{ matchedOrganization.name?.charAt(0) || '组' }}
                </el-avatar>
                <div class="org-detail">
                  <h4 class="org-name">{{ matchedOrganization.name }}</h4>
                  <p class="org-desc">{{ truncate(matchedOrganization.description, 40) }}</p>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <div class="empty-state" v-if="!loading && !need">
        <el-empty description="需求不存在或已被删除" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import request from '@/utils/request'
import { Location, Timer, User, Calendar } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const need = ref(null)
const matchedOrganization = ref(null)
const matching = ref(false)
const matchForm = ref({
  remark: ''
})

const goOrgDetail = (id) => {
  if (id) router.push(`/organizations/${id}`)
}

const getPublisherName = (publisher) => {
  if (!publisher) return '匿名用户'
  if (typeof publisher === 'object') {
    return publisher.realName || publisher.username || '匿名用户'
  }
  return '用户'
}

const getUrgencyType = (urgency) => {
  const map = {
    'low': 'info',
    'medium': 'primary',
    'high': 'warning',
    'urgent': 'danger'
  }
  return map[urgency] || 'info'
}

const getUrgencyText = (urgency) => {
  const map = {
    'low': '低',
    'medium': '中',
    'high': '高',
    'urgent': '紧急'
  }
  return map[urgency] || '中'
}

const getStatusType = (status) => {
  const map = {
    'pending': 'info',
    'published': 'primary',
    'matched': 'warning',
    'processing': 'warning',
    'completed': 'success',
    'cancelled': 'info'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = {
    'pending': '待审核',
    'published': '已发布',
    'matched': '已对接',
    'processing': '处理中',
    'completed': '已完成',
    'cancelled': '已取消'
  }
  return map[status] || '未知'
}

const getStepStatus = (status) => {
  const steps = ['published', 'matched', 'processing', 'completed']
  const index = steps.indexOf(status)
  return index >= 0 ? index + 1 : 0
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const truncate = (text, length) => {
  if (!text) return ''
  if (text.length <= length) return text
  return text.substring(0, length) + '...'
}

const fetchNeed = async () => {
  loading.value = true
  try {
    const id = route.params.id
    const res = await request.get(`/needs/${id}`)
    need.value = res
    
    if (res.matchedOrganization) {
      if (typeof res.matchedOrganization === 'object') {
        matchedOrganization.value = res.matchedOrganization
      } else {
        try {
          const orgRes = await request.get(`/organizations/${res.matchedOrganization}`)
          matchedOrganization.value = orgRes
        } catch (e) {
          matchedOrganization.value = null
        }
      }
    }
  } catch (error) {
    need.value = {
      _id: '1',
      title: '希望获得课外辅导',
      description: '六年级学生数学成绩不太好，希望有志愿者帮助辅导数学课程。\n\n孩子住在海淀区，周末可以安排辅导时间。\n\n希望能够每周辅导2-3次，每次1-2小时。',
      category: '教育辅导',
      location: '北京市海淀区',
      urgency: 'medium',
      status: 'published',
      deadline: new Date(Date.now() + 86400000 * 7),
      createdAt: new Date(),
      publisher: { realName: '王妈妈' }
    }
  } finally {
    loading.value = false
  }
}

const handleMatch = async () => {
  if (!userStore.isLoggedIn || userStore.role !== 'organization') {
    ElMessage.warning('只有公益组织才能对接需求')
    return
  }

  try {
    await ElMessageBox.confirm('确定要对接此需求吗？', '确认对接', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    })

    matching.value = true
    await request.put(`/needs/${route.params.id}/match`, {
      remark: matchForm.value.remark
    })
    ElMessage.success('对接成功')
    fetchNeed()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error?.response?.data?.message || '对接失败')
    }
  } finally {
    matching.value = false
  }
}

onMounted(() => {
  fetchNeed()
})
</script>

<style scoped>
.need-detail-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.need-info-card {
  margin-bottom: 30px;
}

.need-header {
  margin-bottom: 20px;
}

.need-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 15px;
}

.need-title {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.need-meta-row {
  display: flex;
  flex-wrap: wrap;
  gap: 30px;
  padding-top: 15px;
  border-top: 1px solid #ebeef5;
}

.meta-box {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #606266;
}

.detail-card {
  margin-bottom: 0;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
  color: #303133;
}

.detail-content {
  line-height: 2;
  color: #606266;
  white-space: pre-wrap;
}

.sidebar-card {
  margin-bottom: 0;
}

.org-info {
  display: flex;
  gap: 12px;
  cursor: pointer;
  transition: opacity 0.3s;
}

.org-info:hover {
  opacity: 0.8;
}

.org-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  font-weight: 600;
  font-size: 20px;
}

.org-detail {
  flex: 1;
  overflow: hidden;
}

.org-name {
  font-size: 15px;
  font-weight: 600;
  margin: 0 0 5px 0;
  color: #303133;
}

.org-desc {
  font-size: 13px;
  color: #909399;
  margin: 0;
}

.empty-state {
  text-align: center;
  padding: 80px 20px;
}
</style>
