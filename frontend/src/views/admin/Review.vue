<template>
  <div>
    <h3 style="margin-bottom: 16px; font-size: 16px; color: #303133;">
      待审核列表
      <el-tag type="warning" style="margin-left: 8px;">
        {{ total }} 条待审核
      </el-tag>
    </h3>
    
    <div v-loading="loading">
      <div v-if="posts.length === 0" class="empty-container" style="min-height: 200px;">
        <p style="color: #909399;">暂无待审核内容</p>
      </div>
      
      <div
        v-for="post in posts"
        :key="post.id"
        class="card"
        style="margin-bottom: 20px;"
      >
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
          <div style="display: flex; align-items: center; gap: 12px;">
            <span
              class="emotion-tag"
              :style="{ backgroundColor: getCategoryColor(post.emotion_category) }"
            >
              {{ getCategoryName(post.emotion_category) }}
            </span>
            <span class="status-tag pending">待审核</span>
          </div>
          <span style="color: #909399; font-size: 13px;">
            {{ formatTime(post.created_at) }}
          </span>
        </div>
        
        <div class="post-content" style="background: #f9fafc; padding: 16px; border-radius: 8px; margin-bottom: 16px;">
          {{ post.content }}
        </div>
        
        <div style="display: flex; gap: 12px; justify-content: flex-end;">
          <el-button type="danger" @click="showRejectDialog(post)">
            <el-icon><Close /></el-icon>
            拒绝
          </el-button>
          <el-button type="success" @click="handleApprove(post)">
            <el-icon><Check /></el-icon>
            通过
          </el-button>
        </div>
      </div>
      
      <div v-if="total > 0" style="margin-top: 20px; text-align: center;">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="prev, pager, next"
          @current-change="fetchPosts"
        />
      </div>
    </div>
    
    <el-dialog v-model="rejectDialogVisible" title="拒绝原因" width="400px">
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
        <el-button type="danger" :loading="submitting" @click="handleReject">
          确认拒绝
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Check, Close } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { getPendingPosts, reviewPost } from '@/api/admin'

const userStore = useUserStore()

const loading = ref(false)
const submitting = ref(false)
const posts = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)

const rejectDialogVisible = ref(false)
const currentRejectPost = ref(null)
const rejectForm = ref({
  reason: ''
})

const categories = computed(() => userStore.categories)

const getCategoryName = (id) => {
  const cat = categories.value.find(c => c.id === id)
  return cat ? cat.name : id
}

const getCategoryColor = (id) => {
  const cat = categories.value.find(c => c.id === id)
  return cat ? cat.color : '#808080'
}

const formatTime = (timeStr) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  return date.toLocaleDateString('zh-CN') + ' ' + date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

const fetchPosts = async () => {
  loading.value = true
  try {
    const res = await getPendingPosts({
      page: currentPage.value,
      per_page: pageSize.value
    })
    posts.value = res.data.posts
    total.value = res.data.total
  } catch (error) {
    console.error('获取待审核帖子失败:', error)
  } finally {
    loading.value = false
  }
}

const handleApprove = async (post) => {
  submitting.value = true
  try {
    await reviewPost({
      post_id: post.id,
      action: 'approve'
    })
    ElMessage.success('审核通过')
    posts.value = posts.value.filter(p => p.id !== post.id)
    total.value--
  } catch (error) {
    console.error('审核失败:', error)
  } finally {
    submitting.value = false
  }
}

const showRejectDialog = (post) => {
  currentRejectPost.value = post
  rejectForm.value.reason = ''
  rejectDialogVisible.value = true
}

const handleReject = async () => {
  if (!rejectForm.value.reason.trim()) {
    ElMessage.warning('请输入拒绝原因')
    return
  }
  
  submitting.value = true
  try {
    await reviewPost({
      post_id: currentRejectPost.value.id,
      action: 'reject',
      reason: rejectForm.value.reason
    })
    ElMessage.success('已拒绝')
    posts.value = posts.value.filter(p => p.id !== currentRejectPost.value.id)
    total.value--
    rejectDialogVisible.value = false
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
