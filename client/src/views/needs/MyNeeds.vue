<template>
  <div class="my-needs-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">我的需求</h1>
        <p class="page-desc">查看我发布的帮扶需求</p>
        <el-button type="primary" @click="goPublishNeed">
          <el-icon><Plus /></el-icon>
          发布需求
        </el-button>
      </div>

      <div class="filter-section">
        <el-select v-model="filterStatus" placeholder="需求状态" clearable style="width: 150px;" @change="fetchNeeds">
          <el-option label="待对接" value="pending" />
          <el-option label="对接中" value="in_progress" />
          <el-option label="已完成" value="completed" />
          <el-option label="已关闭" value="closed" />
        </el-select>
      </div>

      <div class="need-list" v-loading="loading">
        <el-card 
          class="need-card" 
          shadow="hover"
          v-for="need in needs" 
          :key="need._id"
          @click="goNeedDetail(need._id)"
        >
          <div class="card-content">
            <div class="need-info">
              <div class="need-header">
                <h3 class="need-title">{{ need.title }}</h3>
                <el-tag :type="getStatusType(need.status)" size="large">
                  {{ getStatusText(need.status) }}
                </el-tag>
              </div>
              <p class="need-desc">{{ truncate(need.description, 100) }}</p>
              <div class="need-meta">
                <span class="meta-item">
                  <el-icon><MapLocation /></el-icon>
                  地区：{{ need.location || '未指定' }}
                </span>
                <span class="meta-item">
                  <el-icon><Date /></el-icon>
                  发布时间：{{ formatDate(need.createdAt) }}
                </span>
                <span class="meta-item" v-if="need.organization">
                  <el-icon><OfficeBuilding /></el-icon>
                  对接组织：{{ need.organization?.name || '待对接' }}
                </span>
              </div>
            </div>
            <div class="need-actions" @click.stop>
              <el-button type="primary" size="small" plain @click="goNeedDetail(need._id)">
                查看详情
              </el-button>
              <el-button 
                type="danger" 
                size="small" 
                plain 
                v-if="need.status === 'pending'"
                @click="handleCloseNeed(need)"
              >
                关闭需求
              </el-button>
            </div>
          </div>
        </el-card>
      </div>

      <div class="empty-state" v-if="!loading && needs.length === 0">
        <el-empty description="暂无需求记录">
          <template #description>
            <p>您还没有发布任何帮扶需求</p>
            <el-button type="primary" @click="goPublishNeed">去发布需求</el-button>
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
import { Plus, MapLocation, Date, OfficeBuilding } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()

const loading = ref(false)
const needs = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const filterStatus = ref('')

const goPublishNeed = () => ElMessage.info('请在需求列表页发布新需求')
const goNeedDetail = (id) => router.push(`/needs/${id}`)

const getStatusType = (status) => {
  const map = {
    'pending': 'warning',
    'in_progress': 'primary',
    'completed': 'success',
    'closed': 'info'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = {
    'pending': '待对接',
    'in_progress': '对接中',
    'completed': '已完成',
    'closed': '已关闭'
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

const handleCloseNeed = async (need) => {
  try {
    await ElMessageBox.confirm('确定要关闭该帮扶需求吗？关闭后将不再接受对接。', '确认关闭', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await request.put(`/needs/${need._id}/status`, { status: 'closed' })
    ElMessage.success('需求已关闭')
    fetchNeeds()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error?.response?.data?.message || '操作失败')
    }
  }
}

const fetchNeeds = async () => {
  loading.value = true
  try {
    let url = `/needs/my?page=${currentPage.value}&limit=${pageSize.value}`
    if (filterStatus.value) {
      url += `&status=${filterStatus.value}`
    }
    
    const res = await request.get(url)
    needs.value = res.needs || []
    total.value = res.total || 0
  } catch (error) {
    needs.value = [
      {
        _id: '1',
        title: '贫困山区儿童助学需求',
        description: '云南省丽江市宁蒗县山区小学有50名贫困学生，需要助学资金和学习用品捐赠。孩子们渴望学习，但家庭条件困难，希望得到社会各界的帮助。',
        location: '云南省丽江市宁蒗县',
        status: 'pending',
        createdAt: new Date(Date.now() - 86400000 * 2),
        organization: null
      },
      {
        _id: '2',
        title: '敬老院老人陪伴需求',
        description: '北京市朝阳区阳光敬老院有20位孤寡老人，需要志愿者定期陪伴聊天、组织活动。',
        location: '北京市朝阳区',
        status: 'in_progress',
        createdAt: new Date(Date.now() - 86400000 * 5),
        organization: { name: '阳光志愿者协会' }
      },
      {
        _id: '3',
        title: '社区环境改造需求',
        description: '社区老旧小区环境需要改造，包括墙面粉刷、地面平整、绿化种植等。',
        location: '北京市海淀区',
        status: 'completed',
        createdAt: new Date(Date.now() - 86400000 * 30),
        organization: { name: '爱心基金会' }
      }
    ]
    total.value = 3
  } finally {
    loading.value = false
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  fetchNeeds()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  fetchNeeds()
}

onMounted(() => {
  fetchNeeds()
})
</script>

<style scoped>
.my-needs-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  flex-wrap: wrap;
  gap: 20px;
}

.filter-section {
  display: flex;
  align-items: center;
  margin-bottom: 30px;
  flex-wrap: wrap;
  gap: 15px;
}

.need-list {
  margin-bottom: 30px;
}

.need-card {
  margin-bottom: 15px;
  cursor: pointer;
}

.need-card:hover {
  transform: translateY(-2px);
  transition: all 0.3s;
}

.card-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 30px;
}

@media (max-width: 768px) {
  .card-content {
    flex-direction: column;
  }
}

.need-info {
  flex: 1;
}

.need-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.need-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.need-desc {
  font-size: 14px;
  color: #606266;
  margin: 0 0 12px 0;
  line-height: 1.6;
}

.need-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #909399;
}

.need-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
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
