<template>
  <div class="main-container">
    <div class="page-header">
      <el-button type="text" @click="goBack">
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
    </div>
    
    <div v-loading="loading" class="post-detail">
      <div v-if="post" class="card">
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
          <span
            class="emotion-tag"
            :style="{ backgroundColor: getCategoryColor(post.emotion_category) }"
          >
            {{ getCategoryName(post.emotion_category) }}
          </span>
          <span
            v-if="post.status !== 'approved'"
            class="post-status-badge"
            :class="post.status"
          >
            {{ getStatusText(post.status) }}
          </span>
        </div>
        
        <div class="post-content">{{ post.content }}</div>
        
        <div class="post-meta">
          <span>{{ formatTime(post.created_at) }}</span>
        </div>
        
        <div class="post-actions">
          <span
            class="action-btn"
            :class="{ active: post.is_favorited }"
            @click="handleFavorite"
          >
            <el-icon><Heart v-if="post.is_favorited" /><HeartFilled v-else /></el-icon>
            {{ post.favorites_count }}
          </span>
          <span class="action-btn">
            <el-icon><ChatDotRound /></el-icon>
            {{ post.comments_count }}
          </span>
          <span class="action-btn" @click="showReportDialog">
            <el-icon><Warning /></el-icon>
            举报
          </span>
        </div>
      </div>
      
      <div v-if="post" class="card">
        <h3 style="margin-bottom: 16px; font-size: 16px; color: #303133;">
          评论与回复 ({{ comments.length }})
        </h3>
        
        <div v-if="comments.length === 0" class="empty-container" style="min-height: 100px;">
          <p style="color: #909399;">暂无评论，快来发表第一条评论吧</p>
        </div>
        
        <div v-else>
          <div
            v-for="comment in comments"
            :key="comment.id"
            class="comment-item"
          >
            <div style="display: flex; align-items: center; margin-bottom: 8px;">
              <span class="comment-type-tag" :class="comment.comment_type">
                {{ getCommentTypeText(comment.comment_type) }}
              </span>
              <span style="color: #909399; font-size: 12px;">{{ formatTime(comment.created_at) }}</span>
            </div>
            <div style="color: #303133; line-height: 1.6;">{{ comment.content }}</div>
          </div>
        </div>
      </div>
      
      <div v-if="post && post.status === 'approved'" class="card">
        <h4 style="margin-bottom: 12px; font-size: 14px; color: #303133;">发表评论</h4>
        
        <div style="margin-bottom: 12px;">
          <el-radio-group v-model="commentForm.comment_type" size="small">
            <el-radio-button value="comment">评论</el-radio-button>
            <el-radio-button value="comfort">安慰</el-radio-button>
            <el-radio-button value="suggestion">建议</el-radio-button>
          </el-radio-group>
        </div>
        
        <el-input
          v-model="commentForm.content"
          type="textarea"
          :rows="3"
          placeholder="写下你的想法、安慰或建议..."
          :maxlength="2000"
          show-word-limit
        ></el-input>
        
        <div style="text-align: right; margin-top: 12px;">
          <el-button type="primary" :loading="submittingComment" @click="submitComment">
            发送
          </el-button>
        </div>
      </div>
    </div>
    
    <div style="height: 20px;"></div>
    
    <el-dialog v-model="reportDialogVisible" title="举报内容" width="400px">
      <el-form :model="reportForm" label-width="80px">
        <el-form-item label="举报原因">
          <el-radio-group v-model="reportForm.reason">
            <el-radio value="spam">垃圾广告</el-radio>
            <el-radio value="violence">暴力内容</el-radio>
            <el-radio value="hate_speech">仇恨言论</el-radio>
            <el-radio value="explicit_content">色情内容</el-radio>
            <el-radio value="other">其他</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="详细说明">
          <el-input
            v-model="reportForm.description"
            type="textarea"
            :rows="3"
            placeholder="请详细描述举报原因（可选）"
          ></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reportDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submittingReport" @click="submitReport">
          提交举报
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  ArrowLeft,
  Heart,
  HeartFilled,
  ChatDotRound,
  Warning
} from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { getPost, toggleFavorite } from '@/api/posts'
import { createComment } from '@/api/comments'
import { createReport } from '@/api/reports'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const loading = ref(false)
const post = ref(null)
const comments = ref([])

const commentForm = ref({
  content: '',
  comment_type: 'comment'
})
const submittingComment = ref(false)

const reportDialogVisible = ref(false)
const submittingReport = ref(false)
const reportForm = ref({
  reason: '',
  description: ''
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

const getStatusText = (status) => {
  const map = {
    pending: '待审核',
    approved: '已通过',
    rejected: '已拒绝'
  }
  return map[status] || status
}

const getCommentTypeText = (type) => {
  const map = {
    comment: '评论',
    comfort: '安慰',
    suggestion: '建议'
  }
  return map[type] || type
}

const formatTime = (timeStr) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  const now = new Date()
  const diff = now - date
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)
  
  if (minutes < 1) return '刚刚'
  if (minutes < 60) return `${minutes}分钟前`
  if (hours < 24) return `${hours}小时前`
  if (days < 7) return `${days}天前`
  
  return date.toLocaleDateString('zh-CN')
}

const fetchPost = async () => {
  const postId = route.params.id
  if (!postId) return
  
  loading.value = true
  try {
    const res = await getPost(postId)
    post.value = res.data
    comments.value = res.data.comments || []
  } catch (error) {
    console.error('获取帖子失败:', error)
  } finally {
    loading.value = false
  }
}

const goBack = () => {
  router.back()
}

const handleFavorite = async () => {
  if (!post.value) return
  
  try {
    const res = await toggleFavorite(post.value.id)
    post.value.is_favorited = res.data.is_favorited
    post.value.favorites_count = res.data.favorites_count
    ElMessage.success(res.message)
  } catch (error) {
    console.error('收藏失败:', error)
  }
}

const submitComment = async () => {
  if (!commentForm.value.content.trim()) {
    ElMessage.warning('请输入评论内容')
    return
  }
  
  submittingComment.value = true
  try {
    const res = await createComment({
      post_id: post.value.id,
      content: commentForm.value.content,
      comment_type: commentForm.value.comment_type
    })
    comments.value.push(res.data)
    commentForm.value.content = ''
    post.value.comments_count++
    ElMessage.success('评论成功')
  } catch (error) {
    console.error('评论失败:', error)
  } finally {
    submittingComment.value = false
  }
}

const showReportDialog = () => {
  reportForm.value = { reason: '', description: '' }
  reportDialogVisible.value = true
}

const submitReport = async () => {
  if (!reportForm.value.reason) {
    ElMessage.warning('请选择举报原因')
    return
  }
  
  submittingReport.value = true
  try {
    await createReport({
      post_id: post.value.id,
      reason: reportForm.value.reason,
      description: reportForm.value.description
    })
    ElMessage.success('举报已提交')
    reportDialogVisible.value = false
  } catch (error) {
    console.error('举报失败:', error)
  } finally {
    submittingReport.value = false
  }
}

onMounted(() => {
  fetchPost()
})
</script>
