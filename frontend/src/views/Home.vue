<template>
  <div class="main-container">
    <div class="page-header">
      <h1 class="page-title">心情倾诉</h1>
      <el-button type="primary" @click="goPublish">
        <el-icon><Edit /></el-icon>
        发布
      </el-button>
    </div>
    
    <div class="search-box">
      <el-input
        v-model="searchKeyword"
        placeholder="搜索内容..."
        clearable
        @keyup.enter="handleSearch"
        @clear="handleSearch"
      >
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>
    </div>
    
    <div class="filter-box">
      <span
        class="filter-tag"
        :class="{ active: selectedCategory === 'all' }"
        @click="selectCategory('all')"
      >
        全部
      </span>
      <span
        v-for="cat in categories"
        :key="cat.id"
        class="filter-tag"
        :class="{ active: selectedCategory === cat.id }"
        :style="{ '--cat-color': cat.color }"
        @click="selectCategory(cat.id)"
      >
        {{ cat.name }}
      </span>
    </div>
    
    <div class="filter-box">
      <el-radio-group v-model="viewMode" size="small">
        <el-radio-button label="all">全部</el-radio-button>
        <el-radio-button label="my">我的</el-radio-button>
        <el-radio-button label="favorites">收藏</el-radio-button>
      </el-radio-group>
    </div>
    
    <div v-loading="loading" class="posts-list">
      <div v-if="posts.length === 0 && !loading" class="empty-container">
        <div class="empty-icon">📝</div>
        <p>暂无内容</p>
        <el-button type="primary" @click="goPublish" style="margin-top: 16px">
          发布第一条
        </el-button>
      </div>
      
      <div
        v-for="post in posts"
        :key="post.id"
        class="card"
        @click="goPostDetail(post.id)"
      >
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
        
        <div class="post-content">{{ truncateContent(post.content) }}</div>
        
        <div class="post-meta">
          <span>{{ formatTime(post.created_at) }}</span>
        </div>
        
        <div class="post-actions" @click.stop>
          <span
            class="action-btn"
            :class="{ active: post.is_favorited }"
            @click="handleFavorite(post)"
          >
            <el-icon><Heart v-if="post.is_favorited" /><HeartFilled v-else /></el-icon>
            {{ post.favorites_count }}
          </span>
          <span class="action-btn">
            <el-icon><ChatDotRound /></el-icon>
            {{ post.comments_count }}
          </span>
          <span class="action-btn" @click.stop="showReportDialog(post)">
            <el-icon><Warning /></el-icon>
            举报
          </span>
        </div>
      </div>
      
      <div v-if="hasMore" class="load-more">
        <el-button
          type="primary"
          plain
          :loading="loadingMore"
          @click="loadMore"
          style="width: 100%"
        >
          {{ loadingMore ? '加载中...' : '加载更多' }}
        </el-button>
      </div>
    </div>
    
    <div style="height: 80px;"></div>
    
    <div class="bottom-nav">
      <div
        class="nav-item"
        :class="{ active: currentRoute === 'home' }"
        @click="goRoute('home')"
      >
        <el-icon><HomeFilled /></el-icon>
        <span>首页</span>
      </div>
      <div
        class="nav-item"
        @click="goPublish"
      >
        <el-icon><CirclePlusFilled /></el-icon>
        <span>发布</span>
      </div>
      <div
        class="nav-item"
        :class="{ active: currentRoute === 'my' }"
        @click="goRoute('my')"
      >
        <el-icon><UserFilled /></el-icon>
        <span>我的</span>
      </div>
    </div>
    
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
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  HomeFilled,
  CirclePlusFilled,
  UserFilled,
  Edit,
  Search,
  Heart,
  HeartFilled,
  ChatDotRound,
  Warning
} from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { getPosts, toggleFavorite } from '@/api/posts'
import { createReport } from '@/api/reports'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const loading = ref(false)
const loadingMore = ref(false)
const posts = ref([])
const currentPage = ref(1)
const hasMore = ref(true)
const searchKeyword = ref('')
const selectedCategory = ref('all')
const viewMode = ref('all')

const reportDialogVisible = ref(false)
const submittingReport = ref(false)
const currentReportPost = ref(null)
const reportForm = ref({
  reason: '',
  description: ''
})

const categories = computed(() => userStore.categories)

const currentRoute = computed(() => {
  return route.name?.toLowerCase() || 'home'
})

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

const truncateContent = (content) => {
  if (content.length > 200) {
    return content.substring(0, 200) + '...'
  }
  return content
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

const fetchPosts = async (reset = true) => {
  if (reset) {
    loading.value = true
    currentPage.value = 1
    hasMore.value = true
  } else {
    loadingMore.value = true
  }
  
  try {
    const params = {
      page: currentPage.value,
      category: selectedCategory.value === 'all' ? undefined : selectedCategory.value,
      keyword: searchKeyword.value || undefined,
      user_only: viewMode.value === 'my',
      favorites_only: viewMode.value === 'favorites'
    }
    
    const res = await getPosts(params)
    
    if (reset) {
      posts.value = res.data.posts
    } else {
      posts.value = [...posts.value, ...res.data.posts]
    }
    
    hasMore.value = currentPage.value < res.data.pages
    currentPage.value++
  } catch (error) {
    console.error('获取帖子失败:', error)
  } finally {
    loading.value = false
    loadingMore.value = false
  }
}

const loadMore = () => {
  if (!loadingMore.value && hasMore.value) {
    fetchPosts(false)
  }
}

const selectCategory = (category) => {
  selectedCategory.value = category
  fetchPosts()
}

const handleSearch = () => {
  fetchPosts()
}

const goRoute = (routeName) => {
  router.push({ name: routeName.charAt(0).toUpperCase() + routeName.slice(1) })
}

const goPublish = () => {
  router.push('/publish')
}

const goPostDetail = (id) => {
  router.push(`/post/${id}`)
}

const handleFavorite = async (post) => {
  try {
    const res = await toggleFavorite(post.id)
    post.is_favorited = res.data.is_favorited
    post.favorites_count = res.data.favorites_count
    ElMessage.success(res.message)
  } catch (error) {
    console.error('收藏失败:', error)
  }
}

const showReportDialog = (post) => {
  currentReportPost.value = post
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
      post_id: currentReportPost.value.id,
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

watch([selectedCategory, viewMode], () => {
  fetchPosts()
})

onMounted(() => {
  fetchPosts()
})
</script>
