<template>
  <div class="logs-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>操作日志</span>
        </div>
      </template>
      
      <div class="filter-section">
        <el-select v-model="filter.category" placeholder="选择分类" clearable style="width: 150px" @change="loadLogs">
          <el-option
            v-for="cat in categories"
            :key="cat"
            :label="getCategoryLabel(cat)"
            :value="cat"
          />
        </el-select>
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          style="width: 280px"
          @change="loadLogs"
        />
      </div>
      
      <el-table :data="logs" style="width: 100%" v-loading="loading" stripe>
        <el-table-column prop="action" label="操作" min-width="150" />
        <el-table-column label="分类" min-width="100">
          <template #default="scope">
            <el-tag :type="getCategoryType(scope.row.category)" size="small">
              {{ getCategoryLabel(scope.row.category) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作人" min-width="100">
          <template #default="scope">
            {{ scope.row.user?.name || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="角色" min-width="80">
          <template #default="scope">
            <el-tag :type="scope.row.role === 'teacher' ? 'primary' : 'success'" size="small">
              {{ scope.row.role === 'teacher' ? '教师' : '学生' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作时间" min-width="180">
          <template #default="scope">
            {{ formatDateTime(scope.row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="详情" min-width="300" show-overflow-tooltip>
          <template #default="scope">
            <template v-if="scope.row.details">
              <el-tag v-for="(val, key) in scope.row.details" :key="key" size="small" class="detail-tag">
                {{ key }}: {{ val }}
              </el-tag>
            </template>
            <span v-else>-</span>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="pagination" v-if="pagination.totalItems > 0">
        <el-pagination
          v-model:current-page="pagination.currentPage"
          v-model:page-size="pagination.itemsPerPage"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.totalItems"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadLogs"
          @current-change="loadLogs"
        />
      </div>
      
      <el-empty v-if="logs.length === 0 && !loading" description="暂无操作日志" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { logApi } from '@/api'
import dayjs from 'dayjs'

const userStore = useUserStore()
const isTeacher = computed(() => userStore.isTeacher)

const loading = ref(false)
const logs = ref([])
const categories = ref([])
const dateRange = ref([])
const filter = reactive({
  category: ''
})

const pagination = reactive({
  currentPage: 1,
  itemsPerPage: 20,
  totalItems: 0,
  totalPages: 0
})

const formatDateTime = (date) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm:ss')
}

const getCategoryLabel = (category) => {
  const labels = {
    login: '登录',
    class: '班级管理',
    student: '学生管理',
    attendance: '考勤',
    leave: '请假',
    approval: '审批',
    system: '系统'
  }
  return labels[category] || category
}

const getCategoryType = (category) => {
  const types = {
    login: 'info',
    class: 'primary',
    student: 'success',
    attendance: 'warning',
    leave: 'danger',
    approval: '',
    system: 'info'
  }
  return types[category] || ''
}

const loadCategories = async () => {
  try {
    const response = await logApi.getCategories()
    categories.value = response.data.categories || []
  } catch (error) {
    console.error('加载日志分类失败:', error)
  }
}

const loadLogs = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.currentPage,
      limit: pagination.itemsPerPage
    }
    
    if (filter.category) {
      params.category = filter.category
    }
    
    if (dateRange.value && dateRange.value.length === 2) {
      params.startDate = dateRange.value[0]
      params.endDate = dateRange.value[1]
    }
    
    const response = await logApi.getAll(params)
    logs.value = response.data.logs || []
    
    if (response.data.pagination) {
      pagination.currentPage = response.data.pagination.currentPage
      pagination.itemsPerPage = response.data.pagination.itemsPerPage
      pagination.totalItems = response.data.pagination.totalItems
      pagination.totalPages = response.data.pagination.totalPages
    }
  } catch (error) {
    console.error('加载操作日志失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadCategories()
  loadLogs()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-section {
  display: flex;
  gap: 10px;
  margin-bottom: 15px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.detail-tag {
  margin-right: 5px;
  margin-bottom: 5px;
}
</style>
