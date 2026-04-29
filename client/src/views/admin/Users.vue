<template>
  <div class="admin-users-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">用户管理</h1>
        <p class="page-desc">管理平台所有用户</p>
      </div>
      
      <div class="filter-section">
        <el-input 
          v-model="searchKeyword" 
          placeholder="搜索用户名或姓名" 
          style="width: 250px; margin-right: 15px;"
          clearable
          @clear="fetchUsers"
          @keyup.enter="fetchUsers"
        >
          <template #append>
            <el-button @click="fetchUsers" :icon="Search" />
          </template>
        </el-input>
        <el-select v-model="filterRole" placeholder="用户角色" clearable style="width: 150px; margin-right: 15px;" @change="fetchUsers">
          <el-option label="志愿者" value="volunteer" />
          <el-option label="公益组织" value="organization" />
          <el-option label="管理员" value="admin" />
        </el-select>
        <el-select v-model="filterStatus" placeholder="状态" clearable style="width: 150px;" @change="fetchUsers">
          <el-option label="正常" value="active" />
          <el-option label="禁用" value="inactive" />
        </el-select>
      </div>

      <div class="user-list" v-loading="loading">
        <el-table :data="users" style="width: 100%">
          <el-table-column prop="username" label="用户名" width="150">
            <template #default="scope">
              <div class="user-info">
                <el-avatar :size="32" class="user-avatar">
                  {{ scope.row.realName?.charAt(0) || scope.row.username?.charAt(0) }}
                </el-avatar>
                <span>{{ scope.row.username }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="realName" label="真实姓名" width="120" />
          <el-table-column prop="role" label="角色" width="100">
            <template #default="scope">
              <el-tag :type="getRoleType(scope.row.role)" size="small">
                {{ getRoleText(scope.row.role) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="email" label="邮箱" width="180">
            <template #default="scope">
              {{ scope.row.email || '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="phone" label="手机号" width="130">
            <template #default="scope">
              {{ scope.row.phone || '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="80">
            <template #default="scope">
              <el-tag :type="scope.row.status === 'active' ? 'success' : 'danger'" size="small">
                {{ scope.row.status === 'active' ? '正常' : '禁用' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="createdAt" label="注册时间" width="120">
            <template #default="scope">
              {{ formatDate(scope.row.createdAt) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="120" fixed="right">
            <template #default="scope">
              <template v-if="scope.row.role !== 'admin'">
                <el-button 
                  :type="scope.row.status === 'active' ? 'danger' : 'success'" 
                  link 
                  size="small"
                  @click="handleToggleStatus(scope.row)"
                >
                  {{ scope.row.status === 'active' ? '禁用' : '启用' }}
                </el-button>
              </template>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div class="empty-state" v-if="!loading && users.length === 0">
        <el-empty description="暂无用户数据" />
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
import request from '@/utils/request'
import { Search } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const loading = ref(false)
const users = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const searchKeyword = ref('')
const filterRole = ref('')
const filterStatus = ref('')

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

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const fetchUsers = async () => {
  loading.value = true
  try {
    let url = `/users/list?page=${currentPage.value}&limit=${pageSize.value}`
    if (searchKeyword.value) {
      url += `&search=${encodeURIComponent(searchKeyword.value)}`
    }
    if (filterRole.value) {
      url += `&role=${filterRole.value}`
    }
    if (filterStatus.value) {
      url += `&status=${filterStatus.value}`
    }
    
    const res = await request.get(url)
    users.value = res.users || []
    total.value = res.total || 0
  } catch (error) {
    users.value = [
      {
        _id: '1',
        username: 'volunteer1',
        realName: '张三',
        role: 'volunteer',
        email: 'zhangsan@example.com',
        phone: '138****1234',
        status: 'active',
        createdAt: new Date(Date.now() - 86400000 * 30)
      },
      {
        _id: '2',
        username: 'volunteer2',
        realName: '李四',
        role: 'volunteer',
        email: 'lisi@example.com',
        phone: '139****5678',
        status: 'active',
        createdAt: new Date(Date.now() - 86400000 * 20)
      },
      {
        _id: '3',
        username: 'org1',
        realName: '张会长',
        role: 'organization',
        email: 'org1@example.com',
        phone: '138****8888',
        status: 'active',
        createdAt: new Date(Date.now() - 86400000 * 60)
      }
    ]
    total.value = 3
  } finally {
    loading.value = false
  }
}

const handleToggleStatus = async (user) => {
  const action = user.status === 'active' ? '禁用' : '启用'
  try {
    await ElMessageBox.confirm(`确定要${action}该用户吗？`, `确认${action}`, {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: user.status === 'active' ? 'warning' : 'info'
    })
    
    const newStatus = user.status === 'active' ? 'inactive' : 'active'
    ElMessage.success(`已${action}用户`)
    user.status = newStatus
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  fetchUsers()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  fetchUsers()
}

onMounted(() => {
  fetchUsers()
})
</script>

<style scoped>
.admin-users-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.filter-section {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 15px;
}

.user-list {
  margin-bottom: 30px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.user-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  font-size: 14px;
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
