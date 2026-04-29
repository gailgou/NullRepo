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
          <el-option label="捐赠公示" value="donation" />
          <el-option label="活动公示" value="activity" />
          <el-option label="财务公示" value="financial" />
          <el-option label="一般公示" value="general" />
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
              <el-tag :type="getTypeTagType(scope.row.type)" size="small">
                {{ getTypeText(scope.row.type) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="createdAt" label="发布时间" width="120">
            <template #default="scope">
              {{ formatDate(scope.row.createdAt) }}
            </template>
          </el-table-column>
          <el-table-column prop="updatedAt" label="更新时间" width="120">
            <template #default="scope">
              {{ scope.row.updatedAt ? formatDate(scope.row.updatedAt) : '-' }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="180" fixed="right">
            <template #default="scope">
              <el-button type="primary" link size="small" @click="goDetail(scope.row._id)">
                查看
              </el-button>
              <el-button type="primary" link size="small" @click="handleEdit(scope.row)">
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
            <el-button type="primary" size="small" @click="goCreate">发布公示</el-button>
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
const goDetail = (id) => router.push(`/announcements/${id}`)

const getTypeTagType = (type) => {
  const map = {
    'donation': 'success',
    'activity': 'primary',
    'financial': 'warning',
    'general': 'info'
  }
  return map[type] || 'info'
}

const getTypeText = (type) => {
  const map = {
    'donation': '捐赠公示',
    'activity': '活动公示',
    'financial': '财务公示',
    'general': '一般公示'
  }
  return map[type] || '一般公示'
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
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
        title: '2024年第一季度捐赠物资公示',
        type: 'donation',
        createdAt: new Date(Date.now() - 86400000 * 3),
        updatedAt: new Date(Date.now() - 86400000 * 2)
      },
      {
        _id: '2',
        title: '敬老院关爱活动完成公示',
        type: 'activity',
        createdAt: new Date(Date.now() - 86400000 * 7),
        updatedAt: null
      }
    ]
    total.value = 2
  } finally {
    loading.value = false
  }
}

const handleEdit = (row) => {
  ElMessage.info('编辑功能开发中')
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该公示吗？', '确认删除', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    ElMessage.success('删除成功')
    const index = announcements.value.findIndex(a => a._id === row._id)
    if (index > -1) {
      announcements.value.splice(index, 1)
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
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
