<template>
  <div class="announcement-form-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">{{ isEdit ? '编辑公示' : '发布公示' }}</h1>
        <el-button @click="goBack">
          <el-icon><ArrowLeft /></el-icon>
          返回
        </el-button>
      </div>

      <el-card class="form-card">
        <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
          <el-form-item label="公示标题" prop="title">
            <el-input v-model="form.title" placeholder="请输入公示标题" maxlength="100" />
          </el-form-item>

          <el-form-item label="公示类型" prop="type">
            <el-select v-model="form.type" placeholder="请选择公示类型" style="width: 200px;">
              <el-option label="活动公示" value="activity" />
              <el-option label="捐赠公示" value="donation" />
              <el-option label="其他公示" value="other" />
            </el-select>
          </el-form-item>

          <el-form-item label="公示内容" prop="content">
            <el-input
              v-model="form.content"
              type="textarea"
              :rows="12"
              placeholder="请输入公示内容，支持简单的HTML格式"
              maxlength="10000"
              show-word-limit
            />
          </el-form-item>

          <el-form-item label="关联活动">
            <el-select v-model="form.relatedActivity" placeholder="可选：选择关联的活动" clearable style="width: 300px;">
              <el-option 
                v-for="activity in activities" 
                :key="activity._id" 
                :label="activity.title" 
                :value="activity._id" 
              />
            </el-select>
          </el-form-item>

          <el-form-item>
            <el-button type="primary" :loading="submitting" @click="handleSubmit">
              {{ isEdit ? '保存修改' : '发布公示' }}
            </el-button>
            <el-button type="primary" plain @click="handleSaveDraft" v-if="!isEdit">
              保存草稿
            </el-button>
            <el-button @click="goBack">
              取消
            </el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import request from '@/utils/request'
import { ArrowLeft } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()
const formRef = ref(null)
const submitting = ref(false)

const isEdit = computed(() => !!route.params.id)
const activities = ref([])

const form = reactive({
  title: '',
  type: '',
  content: '',
  relatedActivity: ''
})

const rules = {
  title: [
    { required: true, message: '请输入公示标题', trigger: 'blur' },
    { min: 5, max: 100, message: '标题长度在5-100个字符', trigger: 'blur' }
  ],
  type: [
    { required: true, message: '请选择公示类型', trigger: 'change' }
  ],
  content: [
    { required: true, message: '请输入公示内容', trigger: 'blur' },
    { min: 20, message: '公示内容至少20个字符', trigger: 'blur' }
  ]
}

const goBack = () => router.push('/org/announcements')

const fetchActivities = async () => {
  try {
    const res = await request.get('/activities/my?limit=100')
    activities.value = res.activities || []
  } catch (error) {
    activities.value = []
  }
}

const fetchAnnouncement = async () => {
  if (!isEdit.value) return
  
  try {
    const res = await request.get(`/announcements/${route.params.id}`)
    const announcement = res.announcement || res
    Object.assign(form, {
      title: announcement.title || '',
      type: announcement.type || '',
      content: announcement.content || '',
      relatedActivity: announcement.relatedActivity || ''
    })
  } catch (error) {
    ElMessage.error('获取公示详情失败')
  }
}

const validateForm = async () => {
  try {
    await formRef.value.validate()
    return true
  } catch {
    return false
  }
}

const handleSubmit = async () => {
  const valid = await validateForm()
  if (!valid) return

  submitting.value = true
  try {
    const data = {
      ...form,
      status: 'published'
    }

    if (isEdit.value) {
      await request.put(`/announcements/${route.params.id}`, data)
      ElMessage.success('公示已更新')
    } else {
      await request.post('/announcements', data)
      ElMessage.success('公示已发布')
    }

    router.push('/org/announcements')
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '操作失败')
  } finally {
    submitting.value = false
  }
}

const handleSaveDraft = async () => {
  if (!form.title) {
    ElMessage.warning('请输入公示标题')
    return
  }

  const data = {
    ...form,
    status: 'draft'
  }

  submitting.value = true
  try {
    await request.post('/announcements', data)
    ElMessage.success('草稿已保存')
    router.push('/org/announcements')
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '保存失败')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchActivities()
  fetchAnnouncement()
})
</script>

<style scoped>
.announcement-form-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.form-card {
  max-width: 900px;
}
</style>
