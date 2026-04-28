<template>
  <div class="main-container">
    <div class="page-header">
      <el-button type="text" @click="goBack">
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
      <h1 class="page-title">我的收藏</h1>
    </div>
    
    <div v-loading="loading" class="posts-list">
      <div v-if="posts.length === 0 && !loading" class="empty-container">
        <div class="empty-icon">💔</div>
        <p>暂无收藏内容</p>
        <el-button type="primary" @click="goHome" style="margin-top: 16px;">
          去首页逛逛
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
          <span class="action-btn active" @click.stop="handleFavorite(post)">
            <el-icon><StarFilled /></el-icon>
            已收藏
          </span>
        </div>
        
        <div class="post-content">{{ truncateContent(post.content) }}</div>
        
        <div class="post-meta">
          <span>{{ formatTime(post.created_at) }}</span>
          <span>评论 {{ post.comments_count }}</span>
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
    
    <div style="height: 20px;"></div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, StarFilled } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { getPosts, toggleFavorite } from '@/api/posts'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const loadingMore = ref(false)
const posts = ref([])
const currentPage = ref(1)
const hasMore = ref(true)

const categories = computed(() => userStore.categories)

const getCategoryName = (id) => {
  const cat = categories.value.find(c => c.id === id)
  return cat ? cat.name : id
}

const getCategoryColor = (id) => {
  const cat = categories.value.find(c => c.id === id)
  return cat ? cat.color : '#808080'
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
    const res = await getPosts({
      page: currentPage.value,
      favorites_only: true
    })
    
    if (reset) {
      posts.value = res.data.posts
    } else {
      posts.value = [...posts.value, ...res.data.posts]
    }
    
    hasMore.value = currentPage.value < res.data.pages
    currentPage.value++
  } catch (error) {
    console.error('获取收藏失败:', error)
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

const goBack = () => {
  router.back()
}

const goHome = () => {
  router.push('/home')
}

const goPostDetail = (id) => {
  router.push(`/post/${id}`)
}

const handleFavorite = async (post) => {
  try {
    const res = await toggleFavorite(post.id)
    posts.value = posts.value.filter(p => p.id !== post.id)
    ElMessage.success(res.message)
  } catch (error) {
    console.error('取消收藏失败:', error)
  }
}

onMounted(() => {
  fetchPosts()
})
</script>
