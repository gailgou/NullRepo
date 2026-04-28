<template>
  <div class="main-container">
    <div class="page-header">
      <el-button type="text" @click="goBack">
        <el-icon><ArrowLeft /></el-icon>
        取消
      </el-button>
      <el-button type="primary" :loading="submitting" @click="submitPost">
        发布
      </el-button>
    </div>
    
    <div class="card">
      <div style="margin-bottom: 16px;">
        <label style="display: block; margin-bottom: 8px; font-weight: 500; color: #303133;">
          选择情绪分类
        </label>
        <div class="filter-box" style="margin-bottom: 0;">
          <span
            v-for="cat in categories"
            :key="cat.id"
            class="filter-tag"
            :class="{ active: form.emotion_category === cat.id }"
            :style="{
              '--cat-color': cat.color,
              backgroundColor: form.emotion_category === cat.id ? cat.color : 'transparent',
              borderColor: cat.color,
              color: form.emotion_category === cat.id ? '#fff' : cat.color
            }"
            @click="selectCategory(cat.id)"
          >
            {{ cat.name }}
          </span>
        </div>
      </div>
      
      <div style="margin-bottom: 16px;">
        <label style="display: block; margin-bottom: 8px; font-weight: 500; color: #303133;">
          诉说你的心情
        </label>
        <textarea
          v-model="form.content"
          class="publish-textarea"
          placeholder="在这里写下你的心情、烦恼或困惑...\n\n所有内容都是匿名发布的，请放心倾诉。"
          :maxlength="5000"
          @input="updateWordCount"
        ></textarea>
        <div
          class="word-count"
          :class="{ warning: wordCount > 4000, error: wordCount > 4800 }"
        >
          {{ wordCount }} / 5000
        </div>
      </div>
      
      <el-alert
        title="温馨提示"
        type="info"
        :closable="false"
      >
        <template #default>
          <ul style="margin: 0; padding-left: 20px; font-size: 13px;">
            <li>所有内容均为匿名发布，保护您的隐私</li>
            <li>内容需要审核后才能公开显示，请耐心等待</li>
            <li>请遵守社区规范，不要发布违法违规内容</li>
          </ul>
        </template>
      </el-alert>
    </div>
    
    <div style="height: 20px;"></div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { createPost } from '@/api/posts'

const router = useRouter()
const userStore = useUserStore()

const submitting = ref(false)
const wordCount = ref(0)

const form = ref({
  content: '',
  emotion_category: 'sad'
})

const categories = computed(() => userStore.categories)

const selectCategory = (categoryId) => {
  form.value.emotion_category = categoryId
}

const updateWordCount = () => {
  wordCount.value = form.value.content.length
}

const goBack = () => {
  router.back()
}

const submitPost = async () => {
  if (!form.value.content.trim()) {
    ElMessage.warning('请输入内容')
    return
  }
  
  if (form.value.content.length < 10) {
    ElMessage.warning('内容至少需要10个字符')
    return
  }
  
  submitting.value = true
  try {
    await createPost({
      content: form.value.content,
      emotion_category: form.value.emotion_category
    })
    ElMessage.success('发布成功，正在等待审核')
    router.push('/home')
  } catch (error) {
    console.error('发布失败:', error)
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  if (categories.value.length > 0) {
    form.value.emotion_category = categories.value[0].id
  }
})
</script>
