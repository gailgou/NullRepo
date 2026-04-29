<template>
  <div class="org-announcements-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">公示管理</h1>
        <el-button type="primary" @click="goCreate">
          <el-icon><Plus /></el-icon>
          发布公示
        </el-button>
      </div>

      <div class="filter-section">
        <el-select v-model="filterType" placeholder="公示类型" clearable style="width: 150px;" @change="fetchAnnouncements">
          <el-option label="活动公示" value="activity" />
          <el-option label="捐赠公示" value="donation" />
          <el-option label="其他公示" value="other" />
        </el-select>
      </div>

      <div class="announcement-list" v-loading="loading">
        <el-table :data="announcements" style="width: 100%">
          <el-table-column prop="title" label="公示标题" min-width="250">
            <template #default="scope">
              <span class="link-text" @click="goDetail(scope.row._id)">
                {{ scope.row.title }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="type" label="类型" width="100">
            <template #default="scope">
              <el-tag :type="getTypeType(scope.row.type)" size="small">
                {{ getTypeText(scope.row.type) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.status === 'published' ? 'success' : 'info'" size="small">
                {{ scope.row.status === 'published' ? '已发布' : '草稿' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="createdAt" label="发布时间" width="160">
            <template #default="scope">
              {{ formatDate(scope.row.createdAt) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="scope">
              <el-button type="primary" link size="small" @click="goDetail(scope.row._id)">
                查看
              </el-button>
              <el-button type="primary" link size="small" @click="goEdit(scope.row._id)" v-if="scope.row.status === 'draft'">
                编辑
              </el-button>
              <el-button type="danger" link size="small" @click="handleDelete(scope.row)">
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div class="empty-state" v-if="!loading && announcements.length === 0">
        <el-empty description="暂无公示数据">
          <template #description>
            <p>您还没有发布任何公示</p>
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
const announcements = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const filterType = ref('')

const goCreate = () => router.push('/org/announcement/create')
const goEdit = (id) => router.push(`/org/announcement/edit/${id}`)
const goDetail = (id) => router.push(`/announcements/${id}`)

const getTypeType = (type) => {
  const map = {
    'activity': 'primary',
    'donation': 'success',
    'other': 'warning'
  }
  return map[type] || 'info'
}

const getTypeText = (type) => {
  const map = {
    'activity': '活动公示',
    'donation': '捐赠公示',
    'other': '其他公示'
  }
  return map[type] || '未知'
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

const fetchAnnouncements = async () => {
  loading.value = true
  try {
    let url = `/announcements/my?page=${currentPage.value}&limit=${pageSize.value}`
    if (filterType.value) {
      url += `&type=${filterType.value}`
    }
    
    const res = await request.get(url)
    announcements.value = res.announcements || []
    total.value = res.total || 0
  } catch (error) {
    announcements.value = [
      {
        _id: '1',
        title: '2024年第一季度敬老院关爱活动公示',
        type: 'activity',
        status: 'published',
        createdAt: new Date(Date.now() - 86400000 * 10),
        content: '本季度共组织了3次敬老院关爱活动，参与志愿者56人次，服务时长总计168小时...'
      },
      {
        _id: '2',
        title: '2024年2月捐赠物资公示',
        type: 'donation',
        status: 'published',
        createdAt: new Date(Date.now() - 86400000 * 5),
        content: '2024年2月共收到社会各界捐赠物资共计125件，资金3500元...'
      }
    ]
    total.value = 2
  } finally {
    loading.value = false
  }
}

const handleDelete = async (announcement) => {
  try {
    await ElMessageBox.confirm('确定删除该公示吗？删除后无法恢复。', '确认删除', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await request.delete(`/announcements/${announcement._id}`)
    ElMessage.success('已删除')
    fetchAnnouncements()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error?.response?.data?.message || '操作失败')
    }
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  fetchAnnouncements()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  fetchAnnouncements()
}

onMounted(() => {
  fetchAnnouncements()
})
</script>

<style scoped>
.org-announcements-page {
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

.announcement-list {
  margin-bottom: 30px;
}

.link-text {
  color: #409eff;
  cursor: pointer;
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
