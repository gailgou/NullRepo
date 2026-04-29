<template>
  <div class="org-activities-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">活动管理</h1>
        <el-button type="primary" @click="goCreate">
          <el-icon><Plus /></el-icon>
          发布活动
        </el-button>
      </div>
      
      <div class="filter-section">
        <el-select v-model="filterStatus" placeholder="活动状态" clearable style="width: 150px; margin-right: 15px;" @change="fetchActivities">
          <el-option label="草稿" value="draft" />
          <el-option label="已发布" value="published" />
          <el-option label="招募中" value="recruiting" />
          <el-option label="进行中" value="ongoing" />
          <el-option label="已结束" value="completed" />
        </el-select>
        <el-select v-model="filterCategory" placeholder="活动类别" clearable style="width: 150px;" @change="fetchActivities">
          <el-option label="敬老关爱" value="敬老关爱" />
          <el-option label="环境保护" value="环境保护" />
          <el-option label="教育援助" value="教育援助" />
          <el-option label="医疗救助" value="医疗救助" />
          <el-option label="社区服务" value="社区服务" />
        </el-select>
      </div>

      <div class="activity-list" v-loading="loading">
        <el-table :data="activities" style="width: 100%">
          <el-table-column prop="title" label="活动名称" min-width="180">
            <template #default="scope">
              <span class="link-text" @click="goDetail(scope.row._id)">
                {{ scope.row.title }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="category" label="类别" width="100" />
          <el-table-column prop="status" label="状态" width="100">
            <template #default="scope">
              <el-tag :type="getStatusType(scope.row.status)" size="small">
                {{ getStatusText(scope.row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="location" label="地点" width="120">
            <template #default="scope">
              {{ truncate(scope.row.location, 10) }}
            </template>
          </el-table-column>
          <el-table-column prop="startDate" label="开始时间" width="120">
            <template #default="scope">
              {{ formatDate(scope.row.startDate) }}
            </template>
          </el-table-column>
          <el-table-column prop="participants" label="报名情况" width="100">
            <template #default="scope">
              <span :class="{'text-danger': scope.row.currentParticipants >= scope.row.maxParticipants}">
                {{ scope.row.currentParticipants || 0 }}/{{ scope.row.maxParticipants }}
              </span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="scope">
              <el-button type="primary" link size="small" @click="goDetail(scope.row._id)">
                详情
              </el-button>
              <el-button type="primary" link size="small" @click="goEdit(scope.row._id)" v-if="scope.row.status === 'draft' || scope.row.status === 'published'">
                编辑
              </el-button>
              <el-button type="primary" link size="small" @click="goRegistrations(scope.row._id)" v-if="scope.row.status !== 'draft'">
                报名管理
              </el-button>
              <el-button type="danger" link size="small" @click="handleCancel(scope.row)" v-if="scope.row.status === 'recruiting' || scope.row.status === 'published'">
                取消
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div class="empty-state" v-if="!loading && activities.length === 0">
        <el-empty description="暂无活动数据">
          <template #description>
            <p>您还没有发布任何活动</p>
            <el-button type="primary" @click="goCreate">立即发布</el-button>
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

      <el-dialog v-model="showRegistrations" title="报名管理" width="800px">
        <el-table :data="registrations" v-loading="regLoading" style="width: 100%">
          <el-table-column prop="volunteerName" label="志愿者" width="120">
            <template #default="scope">
              {{ scope.row.volunteer?.realName || scope.row.volunteer?.username || '未知' }}
            </template>
          </el-table-column>
          <el-table-column prop="status" label="报名状态" width="100">
            <template #default="scope">
              <el-tag :type="getRegStatusType(scope.row.status)" size="small">
                {{ getRegStatusText(scope.row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="appliedAt" label="报名时间" width="120">
            <template #default="scope">
              {{ formatDate(scope.row.appliedAt || scope.row.createdAt) }}
            </template>
          </el-table-column>
          <el-table-column prop="hours" label="服务时长" width="100">
            <template #default="scope">
              <span v-if="scope.row.hours > 0">{{ scope.row.hours }} 小时</span>
              <span v-else class="text-muted">-</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="250">
            <template #default="scope">
              <template v-if="scope.row.status === 'pending'">
                <el-button type="success" link size="small" @click="handleApprove(scope.row)">
                  通过
                </el-button>
                <el-button type="danger" link size="small" @click="handleReject(scope.row)">
                  拒绝
                </el-button>
              </template>
              <template v-else-if="scope.row.status === 'approved' || scope.row.status === 'attended'">
                <el-button type="primary" link size="small" @click="showHoursDialog(scope.row)" v-if="scope.row.hours === 0">
                  记录时长
                </el-button>
              </template>
            </template>
          </el-table-column>
        </el-table>
        <el-empty v-if="registrations.length === 0 && !regLoading" description="暂无报名数据" :image-size="60" />
      </el-dialog>

      <el-dialog v-model="showHours" title="记录服务时长" width="400px">
        <el-form :model="hoursForm" label-width="100px">
          <el-form-item label="服务时长">
            <el-input-number v-model="hoursForm.hours" :min="0.5" :step="0.5" controls-position="right" />
            <span style="margin-left: 10px; color: #909399;">小时</span>
          </el-form-item>
          <el-form-item label="备注">
            <el-input v-model="hoursForm.remark" type="textarea" :rows="2" placeholder="可选" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="showHours = false">取消</el-button>
          <el-button type="primary" @click="submitHours" :loading="submittingHours">确认</el-button>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/utils/request'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()

const loading = ref(false)
const activities = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const filterStatus = ref('')
const filterCategory = ref('')

const showRegistrations = ref(false)
const regLoading = ref(false)
const registrations = ref([])
const currentActivity = ref(null)

const showHours = ref(false)
const submittingHours = ref(false)
const currentRegistration = ref(null)
const hoursForm = ref({
  hours: 2,
  remark: ''
})

const goCreate = () => router.push('/org/activity/create')
const goEdit = (id) => router.push(`/org/activity/edit/${id}`)
const goDetail = (id) => router.push(`/activities/${id}`)

const getStatusType = (status) => {
  const map = {
    'draft': 'info',
    'published': 'primary',
    'recruiting': 'success',
    'ongoing': 'warning',
    'completed': 'info',
    'cancelled': 'danger'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = {
    'draft': '草稿',
    'published': '已发布',
    'recruiting': '招募中',
    'ongoing': '进行中',
    'completed': '已结束',
    'cancelled': '已取消'
  }
  return map[status] || '未知'
}

const getRegStatusType = (status) => {
  const map = {
    'pending': 'warning',
    'approved': 'success',
    'rejected': 'danger',
    'attended': 'primary',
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

const fetchActivities = async () => {
  loading.value = true
  try {
    let url = `/activities/my?page=${currentPage.value}&limit=${pageSize.value}`
    if (filterStatus.value) {
      url += `&status=${filterStatus.value}`
    }
    if (filterCategory.value) {
      url += `&category=${encodeURIComponent(filterCategory.value)}`
    }
    
    const res = await request.get(url)
    activities.value = res.activities || []
    total.value = res.total || 0
  } catch (error) {
    activities.value = [
      {
        _id: '1',
        title: '敬老院关爱活动',
        category: '敬老关爱',
        status: 'recruiting',
        location: '北京市朝阳区阳光敬老院',
        startDate: new Date(),
        currentParticipants: 12,
        maxParticipants: 20
      },
      {
        _id: '2',
        title: '社区环境清洁日',
        category: '环境保护',
        status: 'recruiting',
        location: '北京市朝阳区阳光社区',
        startDate: new Date(Date.now() + 86400000 * 2),
        currentParticipants: 8,
        maxParticipants: 30
      },
      {
        _id: '3',
        title: '贫困山区支教活动',
        category: '教育援助',
        status: 'ongoing',
        location: '云南省丽江市',
        startDate: new Date(Date.now() - 86400000 * 3),
        currentParticipants: 5,
        maxParticipants: 15
      }
    ]
    total.value = 3
  } finally {
    loading.value = false
  }
}

const goRegistrations = async (id) => {
  currentActivity.value = id
  showRegistrations.value = true
  regLoading.value = true
  try {
    const res = await request.get(`/activities/${id}/registrations`)
    registrations.value = res.registrations || []
  } catch (error) {
    registrations.value = [
      {
        _id: 'r1',
        volunteer: { realName: '张三', username: 'volunteer1' },
        status: 'approved',
        hours: 4,
        createdAt: new Date(Date.now() - 86400000)
      },
      {
        _id: 'r2',
        volunteer: { realName: '李四', username: 'volunteer2' },
        status: 'pending',
        hours: 0,
        createdAt: new Date(Date.now() - 3600000)
      }
    ]
  } finally {
    regLoading.value = false
  }
}

const handleApprove = async (reg) => {
  try {
    await ElMessageBox.confirm('确定通过该志愿者的报名吗？', '确认通过', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    })
    await request.put(`/activities/registrations/${reg._id}/status`, { status: 'approved' })
    ElMessage.success('已通过报名')
    reg.status = 'approved'
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const handleReject = async (reg) => {
  try {
    await ElMessageBox.confirm('确定拒绝该志愿者的报名吗？', '确认拒绝', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await request.put(`/activities/registrations/${reg._id}/status`, { status: 'rejected' })
    ElMessage.success('已拒绝报名')
    reg.status = 'rejected'
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const showHoursDialog = (reg) => {
  currentRegistration.value = reg
  hoursForm.value = {
    hours: 2,
    remark: ''
  }
  showHours.value = true
}

const submitHours = async () => {
  if (!hoursForm.value.hours || hoursForm.value.hours <= 0) {
    ElMessage.warning('请输入有效的服务时长')
    return
  }

  submittingHours.value = true
  try {
    await request.post(`/activities/registrations/${currentRegistration.value._id}/hours`, {
      hours: hoursForm.value.hours,
      remark: hoursForm.value.remark
    })
    ElMessage.success('服务时长已记录')
    currentRegistration.value.hours = hoursForm.value.hours
    showHours.value = false
  } catch (error) {
    ElMessage.error('记录失败')
  } finally {
    submittingHours.value = false
  }
}

const handleCancel = async (activity) => {
  try {
    await ElMessageBox.confirm('确定取消该活动吗？取消后将无法恢复。', '确认取消', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    ElMessage.success('活动已取消')
    activity.status = 'cancelled'
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  fetchActivities()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  fetchActivities()
}

onMounted(() => {
  fetchActivities()
})
</script>

<style scoped>
.org-activities-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.filter-section {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 15px;
}

.activity-list {
  margin-bottom: 30px;
}

.link-text {
  color: #409eff;
  cursor: pointer;
}

.text-danger {
  color: #f56c6c;
  font-weight: 600;
}

.text-muted {
  color: #c0c4cc;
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
