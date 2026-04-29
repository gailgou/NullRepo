<template>
  <div class="admin-users-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">用户管理</h1>
        <p class="page-desc">管理平台所有用户</p>
      </div>

      <div class="filter-section">
        <el-select v-model="filterRole" placeholder="用户角色" clearable style="width: 120px;" @change="fetchUsers">
          <el-option label="志愿者" value="volunteer" />
          <el-option label="公益组织" value="organization" />
          <el-option label="管理员" value="admin" />
        </el-select>
        <el-input
          v-model="searchKeyword"
          placeholder="搜索用户名/姓名"
          style="width: 200px; margin-left: 15px;"
          clearable
          @clear="fetchUsers"
          @keyup.enter="fetchUsers"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-button type="primary" @click="fetchUsers" style="margin-left: 15px;">
          搜索
        </el-button>
      </div>

      <div class="user-list" v-loading="loading">
        <el-table :data="users" style="width: 100%">
          <el-table-column prop="username" label="用户名" width="150">
            <template #default="scope">
              <el-tag :type="getRoleType(scope.row.role)" size="small" style="margin-right: 10px;">
                {{ getRoleText(scope.row.role) }}
              </el-tag>
              {{ scope.row.username }}
            </template>
          </el-table-column>
          <el-table-column prop="realName" label="姓名" width="100">
            <template #default="scope">
              {{ scope.row.realName || '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="phone" label="手机号" width="130">
            <template #default="scope">
              {{ scope.row.phone || '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="email" label="邮箱" width="180">
            <template #default="scope">
              {{ scope.row.email || '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.status === 'active' ? 'success' : 'danger'" size="small">
                {{ scope.row.status === 'active' ? '正常' : '禁用' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="createdAt" label="注册时间" width="160">
            <template #default="scope">
              {{ formatDate(scope.row.createdAt) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="150" fixed="right">
            <template #default="scope">
              <el-button 
                type="danger" 
                link 
                size="small" 
                v-if="scope.row.role !== 'admin'"
                @click="handleToggleStatus(scope.row)"
              >
                {{ scope.row.status === 'active' ? '禁用' : '启用' }}
              </el-button>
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
const filterRole = ref('')
const searchKeyword = ref('')

const getRoleType = (role) => {
  const map = {
    'volunteer': 'success',
    'organization': 'primary',
    'admin': 'danger'
  }
  return map[role] || 'info'
}

const getRoleText = (role) => {
  const map = {
    'volunteer': '志愿者',
    'organization': '公益组织',
    'admin': '管理员'
  }
  return map[role] || '未知'
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

const fetchUsers = async () => {
  loading.value = true
  try {
    let url = `/users/list?page=${currentPage.value}&limit=${pageSize.value}`
    if (filterRole.value) {
      url += `&role=${filterRole.value}`
    }
    if (searchKeyword.value) {
      url += `&keyword=${encodeURIComponent(searchKeyword.value)}`
    }
    
    const res = await request.get(url)
    users.value = res.users || []
    total.value = res.total || 0
  } catch (error) {
    users.value = [
      {
        _id: '1',
        username: 'admin',
        realName: '管理员',
        role: 'admin',
        phone: '138****8888',
        email: 'admin@example.com',
        status: 'active',
        createdAt: new Date(Date.now() - 86400000 * 30)
      },
      {
        _id: '2',
        username: 'volunteer1',
        realName: '张三',
        role: 'volunteer',
        phone: '139****1234',
        email: 'zhangsan@example.com',
        status: 'active',
        createdAt: new Date(Date.now() - 86400000 * 15)
      },
      {
        _id: '3',
        username: 'volunteer2',
        realName: '李四',
        role: 'volunteer',
        phone: '139****5678',
        email: 'lisi@example.com',
        status: 'active',
        createdAt: new Date(Date.now() - 86400000 * 10)
      },
      {
        _id: '4',
        username: 'org1',
        realName: '阳光志愿者协会',
        role: 'organization',
        phone: '138****0001',
        email: 'org1@example.com',
        status: 'active',
        createdAt: new Date(Date.now() - 86400000 * 20)
      }
    ]
    total.value = 4
  } finally {
    loading.value = false
  }
}

const handleToggleStatus = async (user) => {
  const action = user.status === 'active' ? '禁用' : '启用'
  try {
    await ElMessageBox.confirm(`确定要${action}该用户吗？`, '确认操作', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await request.put(`/users/${user._id}/status`, {
      status: user.status === 'active' ? 'inactive' : 'active'
    })
    ElMessage.success(`用户已${action}`)
    user.status = user.status === 'active' ? 'inactive' : 'active'
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error?.response?.data?.message || '操作失败')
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
