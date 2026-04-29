<template>
  <div class="profile-page">
    <div class="page-container">
      <el-row :gutter="30">
        <el-col :span="8">
          <el-card class="profile-card">
            <div class="profile-header">
              <el-avatar :size="80" class="user-avatar">
                {{ userStore.realName?.charAt(0) || userStore.username?.charAt(0) || '用' }}
              </el-avatar>
              <h2 class="user-name">{{ userStore.realName || userStore.username }}</h2>
              <el-tag :type="getRoleType(userStore.role)" size="large">
                {{ getRoleText(userStore.role) }}
              </el-tag>
            </div>
            <el-divider />
            <div class="profile-info">
              <div class="info-item">
                <span class="info-label">用户名</span>
                <span class="info-value">{{ userStore.username || '-' }}</span>
              </div>
              <div class="info-item" v-if="userStore.email">
                <span class="info-label">邮箱</span>
                <span class="info-value">{{ userStore.email }}</span>
              </div>
              <div class="info-item" v-if="userStore.phone">
                <span class="info-label">手机号</span>
                <span class="info-value">{{ userStore.phone }}</span>
              </div>
              <div class="info-item" v-if="userStore.skills && userStore.skills.length > 0">
                <span class="info-label">技能标签</span>
                <div class="skills-tags">
                  <el-tag size="small" v-for="skill in userStore.skills" :key="skill">{{ skill }}</el-tag>
                </div>
              </div>
              <div class="info-item" v-if="userStore.role === 'volunteer'">
                <span class="info-label">服务时长</span>
                <span class="info-value highlight">{{ userStore.totalHours || 0 }} 小时</span>
              </div>
            </div>
            <el-divider />
            <div class="profile-actions">
              <el-button type="primary" @click="showEditDialog = true" :icon="Edit">
                编辑资料
              </el-button>
              <el-button @click="showPasswordDialog = true" :icon="Lock">
                修改密码
              </el-button>
            </div>
          </el-card>

          <el-card class="stats-card" style="margin-top: 20px;">
            <template #header>
              <h3>我的数据</h3>
            </template>
            <el-row :gutter="10">
              <el-col :span="12">
                <div class="stat-item">
                  <div class="stat-num">{{ stats.activities || 0 }}</div>
                  <div class="stat-text">参与活动</div>
                </div>
              </el-col>
              <el-col :span="12">
                <div class="stat-item">
                  <div class="stat-num">{{ stats.hours || 0 }}</div>
                  <div class="stat-text">服务时长</div>
                </div>
              </el-col>
              <el-col :span="12">
                <div class="stat-item">
                  <div class="stat-num">{{ stats.donations || 0 }}</div>
                  <div class="stat-text">捐赠记录</div>
                </div>
              </el-col>
              <el-col :span="12">
                <div class="stat-item">
                  <div class="stat-num">{{ stats.needs || 0 }}</div>
                  <div class="stat-text">发布需求</div>
                </div>
              </el-col>
            </el-row>
          </el-card>
        </el-col>

        <el-col :span="16">
          <el-card class="recent-card">
            <template #header>
              <div class="card-header">
                <h3>最近活动</h3>
                <el-button text type="primary" @click="goMyActivities">查看全部 →</el-button>
              </div>
            </template>
            <div class="activity-list" v-if="recentActivities.length > 0">
              <div class="activity-item" v-for="activity in recentActivities" :key="activity._id" @click="goActivityDetail(activity.activity?._id || activity._id)">
                <div class="activity-info">
                  <h4 class="activity-title">
                    {{ activity.activity?.title || activity.title }}
                  </h4>
                  <div class="activity-meta">
                    <span class="meta-item">
                      <el-icon><Calendar /></el-icon>
                      {{ formatDate(activity.activity?.startDate || activity.startDate) }}
                    </span>
                    <span class="meta-item">
                      <el-icon><Location /></el-icon>
                      {{ activity.activity?.location || activity.location || '未设置' }}
                    </span>
                  </div>
                </div>
                <div class="activity-status">
                  <el-tag :type="getRegStatusType(activity.status)" v-if="activity.status">
                    {{ getRegStatusText(activity.status) }}
                  </el-tag>
                  <span class="hours" v-if="activity.hours > 0">
                    {{ activity.hours }} 小时
                  </span>
                </div>
              </div>
            </div>
            <el-empty v-else description="暂无参与活动" :image-size="60" />
          </el-card>

          <el-card class="recent-card" style="margin-top: 20px;">
            <template #header>
              <div class="card-header">
                <h3>最近捐赠</h3>
                <el-button text type="primary" @click="goMyDonations">查看全部 →</el-button>
              </div>
            </template>
            <div class="donation-list" v-if="recentDonations.length > 0">
              <div class="donation-item" v-for="donation in recentDonations" :key="donation._id">
                <div class="donation-info">
                  <h4 class="donation-title">{{ donation.title || donation.description }}</h4>
                  <div class="donation-meta">
                    <el-tag :type="getTypeType(donation.type)" size="small">
                      {{ getTypeText(donation.type) }}
                    </el-tag>
                    <span class="amount" v-if="donation.type === 'money' && donation.amount">
                      ¥{{ donation.amount }}
                    </span>
                    <span class="quantity" v-if="donation.type === 'material' && donation.quantity">
                      {{ donation.quantity }} 件
                    </span>
                  </div>
                </div>
                <div class="donation-status">
                  <el-tag :type="getStatusTagType(donation.status)" size="small">
                    {{ getStatusText(donation.status) }}
                  </el-tag>
                </div>
              </div>
            </div>
            <el-empty v-else description="暂无捐赠记录" :image-size="60" />
          </el-card>
        </el-col>
      </el-row>

      <el-dialog v-model="showEditDialog" title="编辑资料" width="500px">
        <el-form :model="editForm" label-width="100px">
          <el-form-item label="真实姓名">
            <el-input v-model="editForm.realName" placeholder="请输入真实姓名" />
          </el-form-item>
          <el-form-item label="邮箱">
            <el-input v-model="editForm.email" placeholder="请输入邮箱" />
          </el-form-item>
          <el-form-item label="手机号">
            <el-input v-model="editForm.phone" placeholder="请输入手机号" />
          </el-form-item>
          <el-form-item label="技能标签" v-if="userStore.role === 'volunteer'">
            <el-select v-model="editForm.skills" multiple placeholder="选择技能标签" style="width: 100%;">
              <el-option label="教学辅导" value="教学辅导" />
              <el-option label="医疗护理" value="医疗护理" />
              <el-option label="法律服务" value="法律服务" />
              <el-option label="心理咨询" value="心理咨询" />
              <el-option label="翻译服务" value="翻译服务" />
              <el-option label="摄影摄像" value="摄影摄像" />
              <el-option label="活动策划" value="活动策划" />
              <el-option label="其他" value="其他" />
            </el-select>
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="showEditDialog = false">取消</el-button>
          <el-button type="primary" @click="updateProfile" :loading="updating">保存</el-button>
        </template>
      </el-dialog>

      <el-dialog v-model="showPasswordDialog" title="修改密码" width="500px">
        <el-form :model="passwordForm" label-width="100px">
          <el-form-item label="原密码">
            <el-input v-model="passwordForm.oldPassword" type="password" show-password placeholder="请输入原密码" />
          </el-form-item>
          <el-form-item label="新密码">
            <el-input v-model="passwordForm.newPassword" type="password" show-password placeholder="请输入新密码" />
          </el-form-item>
          <el-form-item label="确认密码">
            <el-input v-model="passwordForm.confirmPassword" type="password" show-password placeholder="请再次输入新密码" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="showPasswordDialog = false">取消</el-button>
          <el-button type="primary" @click="updatePassword" :loading="updatingPassword">确认修改</el-button>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import request from '@/utils/request'
import { Edit, Lock, Calendar, Location } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

const showEditDialog = ref(false)
const showPasswordDialog = ref(false)
const updating = ref(false)
const updatingPassword = ref(false)
const recentActivities = ref([])
const recentDonations = ref([])
const stats = ref({
  activities: 0,
  hours: 0,
  donations: 0,
  needs: 0
})

const editForm = reactive({
  realName: '',
  email: '',
  phone: '',
  skills: []
})

const passwordForm = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const goMyActivities = () => router.push('/my-activities')
const goMyDonations = () => router.push('/my-donations')
const goActivityDetail = (id) => id && router.push(`/activities/${id}`)

const getRoleType = (role) => {
  const map = {
    'admin': 'danger',
    'volunteer': 'success',
    'organization': 'warning'
  }
  return map[role] || 'info'
}

const getRoleText = (role) => {
  const map = {
    'admin': '管理员',
    'volunteer': '志愿者',
    'organization': '公益组织'
  }
  return map[role] || '用户'
}

const getRegStatusType = (status) => {
  const map = {
    'pending': 'warning',
    'approved': 'success',
    'rejected': 'danger',
    'attended': 'success',
    'completed': 'success'
  }
  return map[status] || 'info'
}

const getRegStatusText = (status) => {
  const map = {
    'pending': '待审核',
    'approved': '已通过',
    'rejected': '已拒绝',
    'attended': '已签到',
    'completed': '已完成'
  }
  return map[status] || '未知'
}

const getTypeType = (type) => {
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
    'rejected': '已退回'
  }
  return map[status] || '待接收'
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const fetchUserData = async () => {
  try {
    await userStore.getProfile()
    
    editForm.realName = userStore.realName || ''
    editForm.email = userStore.email || ''
    editForm.phone = userStore.phone || ''
    editForm.skills = userStore.skills || []

    try {
      const activitiesRes = await request.get('/activities/my')
      const activities = activitiesRes.registrations || []
      recentActivities.value = activities.slice(0, 5)
      stats.value.activities = activities.length
      stats.value.hours = userStore.totalHours || 0
    } catch (e) {
      console.error('获取我的活动失败', e)
    }

    try {
      const donationsRes = await request.get('/donations/my')
      const donations = donationsRes.donations || []
      recentDonations.value = donations.slice(0, 5)
      stats.value.donations = donations.length
    } catch (e) {
      console.error('获取我的捐赠失败', e)
    }
  } catch (error) {
    console.error('获取用户信息失败', error)
  }
}

const updateProfile = async () => {
  updating.value = true
  try {
    const data = {}
    if (editForm.realName) data.realName = editForm.realName
    if (editForm.email) data.email = editForm.email
    if (editForm.phone) data.phone = editForm.phone
    if (editForm.skills && editForm.skills.length > 0) data.skills = editForm.skills

    await request.put('/users/profile', data)
    await userStore.getProfile()
    ElMessage.success('资料更新成功')
    showEditDialog.value = false
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '更新失败')
  } finally {
    updating.value = false
  }
}

const updatePassword = async () => {
  if (!passwordForm.oldPassword || !passwordForm.newPassword || !passwordForm.confirmPassword) {
    ElMessage.warning('请填写所有密码字段')
    return
  }
  if (passwordForm.newPassword !== passwordForm.confirmPassword) {
    ElMessage.warning('两次输入的密码不一致')
    return
  }

  updatingPassword.value = true
  try {
    await request.put('/users/password', {
      oldPassword: passwordForm.oldPassword,
      newPassword: passwordForm.newPassword
    })
    ElMessage.success('密码修改成功')
    showPasswordDialog.value = false
    passwordForm.oldPassword = ''
    passwordForm.newPassword = ''
    passwordForm.confirmPassword = ''
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '修改失败')
  } finally {
    updatingPassword.value = false
  }
}

onMounted(() => {
  fetchUserData()
})
</script>

<style scoped>
.profile-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.profile-card {
  text-align: center;
}

.profile-header {
  padding: 20px 0;
}

.user-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  font-weight: 600;
  font-size: 32px;
}

.user-name {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 15px 0 10px 0;
}

.profile-info {
  text-align: left;
}

.info-item {
  display: flex;
  padding: 12px 0;
  border-bottom: 1px solid #f5f7fa;
  flex-wrap: wrap;
  gap: 10px;
}

.info-item:last-child {
  border-bottom: none;
}

.info-label {
  width: 80px;
  color: #909399;
  font-size: 14px;
  flex-shrink: 0;
}

.info-value {
  color: #303133;
  font-size: 14px;
  flex: 1;
}

.info-value.highlight {
  color: #409eff;
  font-weight: 600;
}

.skills-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}

.profile-actions {
  display: flex;
  gap: 10px;
  justify-content: center;
}

.stats-card .stat-item {
  text-align: center;
  padding: 15px 0;
}

.stats-card .stat-num {
  font-size: 28px;
  font-weight: 700;
  color: #409eff;
}

.stats-card .stat-text {
  font-size: 13px;
  color: #909399;
  margin-top: 5px;
}

.recent-card .card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.activity-list, .donation-list {
  padding: 10px 0;
}

.activity-item, .donation-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 0;
  border-bottom: 1px solid #f5f7fa;
  cursor: pointer;
  transition: background-color 0.3s;
}

.activity-item:hover, .donation-item:hover {
  background-color: #f5f7fa;
  margin: 0 -10px;
  padding-left: 10px;
  padding-right: 10px;
}

.activity-item:last-child, .donation-item:last-child {
  border-bottom: none;
}

.activity-title, .donation-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px 0;
}

.activity-meta, .donation-meta {
  display: flex;
  align-items: center;
  gap: 15px;
  flex-wrap: wrap;
}

.activity-meta .meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #909399;
}

.activity-status, .donation-status {
  display: flex;
  align-items: center;
  gap: 10px;
}

.activity-status .hours {
  color: #67c23a;
  font-weight: 600;
}

.donation-meta .amount, .donation-meta .quantity {
  font-size: 14px;
  font-weight: 600;
  color: #e6a23c;
}
</style>
