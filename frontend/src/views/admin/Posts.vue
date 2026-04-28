<template>
  <div>
    <h3 style="margin-bottom: 16px; font-size: 16px; color: #303133;">
      帖子管理
    </h3>
    
    <div style="margin-bottom: 16px; display: flex; gap: 16px; flex-wrap: wrap; align-items: center;">
      <el-select v-model="statusFilter" placeholder="状态筛选" size="small" style="width: 120px;" @change="fetchPosts">
        <el-option label="全部" value="all" />
        <el-option label="待审核" value="pending" />
        <el-option label="已通过" value="approved" />
        <el-option label="已拒绝" value="rejected" />
      </el-select>
      
      <el-select v-model="removedFilter" placeholder="是否下架" size="small" style="width: 120px;" @change="fetchPosts" clearable>
        <el-option label="已下架" value="true" />
        <el-option label="未下架" value="false" />
      </el-select>
      
      <el-input
        v-model="searchKeyword"
        placeholder="搜索内容..."
        size="small"
        style="width: 200px;"
        clearable
        @keyup.enter="fetchPosts"
        @clear="fetchPosts"
      />
      
      <el-button type="primary" size="small" @click="fetchPosts">
        <el-icon><Search /></el-icon>
        查询
      </el-button>
    </div>
    
    <div v-loading="loading">
      <el-table :data="posts" stripe style="width: 100%;">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="content" label="内容" min-width="300">
          <template #default="{ row }">
            <el-tooltip :content="row.content" placement="top" :disabled="row.content.length <= 50">
              <span>{{ row.content.length > 50 ? row.content.substring(0, 50) + '...' : row.content }}</span>
            </el-tooltip>
          </template>
        </el-table-column>
        <el-table-column prop="emotion_category" label="分类" width="100">
          <template #default="{ row }">
            <span
              class="emotion-tag"
              :style="{ backgroundColor: getCategoryColor(row.emotion_category), fontSize: '11px', padding: '2px 8px' }"
            >
              {{ getCategoryName(row.emotion_category) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <span class="status-tag" :class="row.is_removed ? 'removed' : row.status">
              {{ row.is_removed ? '已下架' : getStatusText(row.status) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="发布时间" width="160">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="viewDetail(row)">
              详情
            </el-button>
            <template v-if="!row.is_removed && row.status === 'approved'">
              <el-button type="danger" link size="small" @click="showRemoveDialog(row)">
                下架
              </el-button>
            </template>
            <template v-else-if="row.is_removed">
              <el-button type="success" link size="small" @click="handleRestore(row)">
                恢复
              </el-button>
            </template>
            <template v-else-if="row.status === 'pending'">
              <el-button type="success" link size="small" @click="handleApprove(row)">
                通过
              </el-button>
              <el-button type="danger" link size="small" @click="showRejectDialog(row)">
                拒绝
              </el-button>
            </template>
          </template>
        </el-table-column>
      </el-table>
      
      <div style="margin-top: 20px; text-align: center;">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="total, prev, pager, next"
          @current-change="fetchPosts"
        />
      </div>
    </div>
    
    <el-dialog v-model="detailDialogVisible" title="帖子详情" width="600px">
      <div v-if="currentPost">
        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 16px;">
          <span
            class="emotion-tag"
            :style="{ backgroundColor: getCategoryColor(currentPost.emotion_category) }"
          >
            {{ getCategoryName(currentPost.emotion_category) }}
          </span>
          <span class="status-tag" :class="currentPost.is_removed ? 'removed' : currentPost.status">
            {{ currentPost.is_removed ? '已下架' : getStatusText(currentPost.status) }}
          </span>
        </div>
        <div style="background: #f9fafc; padding: 16px; border-radius: 8px; margin-bottom: 16px;">
          <p style="white-space: pre-wrap; line-height: 1.8;">{{ currentPost.content }}</p>
        </div>
        <div style="color: #909399; font-size: 13px;">
          <p>发布时间: {{ formatTime(currentPost.created_at) }}</p>
          <p>评论数: {{ currentPost.comments_count }}</p>
          <p>收藏数: {{ currentPost.favorites_count }}</p>
        </div>
      </div>
    </el-dialog>
    
    <el-dialog v-model="removeDialogVisible" title="下架帖子" width="400px">
      <el-form :model="removeForm" label-width="80px">
        <el-form-item label="下架原因">
          <el-input
            v-model="removeForm.reason"
            type="textarea"
            :rows="3"
            placeholder="请输入下架原因"
          ></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="removeDialogVisible = false">取消</el-button>
        <el-button type="danger" :loading="submitting" @click="submitRemove">
          确认下架
        </el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="rejectDialogVisible" title="拒绝帖子" width="400px">
      <el-form :model="rejectForm" label-width="80px">
        <el-form-item label="拒绝原因">
          <el-input
            v-model="rejectForm.reason"
            type="textarea"
            :rows="3"
            placeholder="请输入拒绝原因"
          ></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rejectDialogVisible = false">取消</el-button>
        <el-button type="danger" :loading="submitting" @click="submitReject">
          确认拒绝
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { getAllPosts, removePost, restorePost, reviewPost } from '@/api/admin'

const userStore = useUserStore()

const loading = ref(false)
const submitting = ref(false)
const posts = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const statusFilter = ref('all')
const removedFilter = ref(undefined)
const searchKeyword = ref('')

const detailDialogVisible = ref(false)
const removeDialogVisible = ref(false)
const rejectDialogVisible = ref(false)
const currentPost = ref(null)
const removeForm = ref({ reason: '' })
const rejectForm = ref({ reason: '' })

const categories = computed(() => userStore.categories)

const getCategoryName = (id) => {
  const cat = categories.value.find(c => c.id === id)
  return cat ? cat.name : id
}

const getCategoryColor = (id) => {
  const cat = categories.value.find(c => c.id === id)
  return cat ? cat.color : '#808080'
}

const getStatusText = (status) => {
  const map = {
    pending: '待审核',
    approved: '已通过',
    rejected: '已拒绝'
  }
  return map[status] || status
}

const formatTime = (timeStr) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  return date.toLocaleDateString('zh-CN') + ' ' + date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

const fetchPosts = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      per_page: pageSize.value
    }
    
    if (statusFilter.value !== 'all') {
      params.status = statusFilter.value
    }
    
    if (removedFilter.value !== undefined && removedFilter.value !== '') {
      params.is_removed = removedFilter.value
    }
    
    const res = await getAllPosts(params)
    posts.value = res.data.posts
    total.value = res.data.total
  } catch (error) {
    console.error('获取帖子列表失败:', error)
  } finally {
    loading.value = false
  }
}

const viewDetail = (row) => {
  currentPost.value = row
  detailDialogVisible.value = true
}

const showRemoveDialog = (row) => {
  currentPost.value = row
  removeForm.value.reason = ''
  removeDialogVisible.value = true
}

const submitRemove = async () => {
  if (!removeForm.value.reason.trim()) {
    ElMessage.warning('请输入下架原因')
    return
  }
  
  submitting.value = true
  try {
    await removePost(currentPost.value.id, {
      reason: removeForm.value.reason
    })
    ElMessage.success('下架成功')
    removeDialogVisible.value = false
    fetchPosts()
  } catch (error) {
    console.error('下架失败:', error)
  } finally {
    submitting.value = false
  }
}

const handleRestore = async (row) => {
  try {
    await ElMessageBox.confirm('确定要恢复此帖子吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await restorePost(row.id)
    ElMessage.success('恢复成功')
    fetchPosts()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('恢复失败:', error)
    }
  }
}

const handleApprove = async (row) => {
  try {
    await ElMessageBox.confirm('确定要通过此帖子吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    })
    
    await reviewPost({
      post_id: row.id,
      action: 'approve'
    })
    ElMessage.success('审核通过')
    fetchPosts()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('审核失败:', error)
    }
  }
}

const showRejectDialog = (row) => {
  currentPost.value = row
  rejectForm.value.reason = ''
  rejectDialogVisible.value = true
}

const submitReject = async () => {
  if (!rejectForm.value.reason.trim()) {
    ElMessage.warning('请输入拒绝原因')
    return
  }
  
  submitting.value = true
  try {
    await reviewPost({
      post_id: currentPost.value.id,
      action: 'reject',
      reason: rejectForm.value.reason
    })
    ElMessage.success('已拒绝')
    rejectDialogVisible.value = false
    fetchPosts()
  } catch (error) {
    console.error('拒绝失败:', error)
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchPosts()
})
</script>
