<template>
  <div class="activity-form-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">{{ isEdit ? '编辑活动' : '发布活动' }}</h1>
        <p class="page-desc">{{ isEdit ? '修改活动信息' : '创建新的公益活动' }}</p>
      </div>

      <el-card class="form-card">
        <el-form 
          ref="formRef" 
          :model="form" 
          :rules="rules" 
          label-width="120px"
          label-position="left"
          style="max-width: 800px;"
        >
          <el-form-item label="活动标题" prop="title">
            <el-input v-model="form.title" placeholder="请输入活动标题" />
          </el-form-item>

          <el-form-item label="活动类别" prop="category">
            <el-select v-model="form.category" placeholder="请选择活动类别" style="width: 100%;">
              <el-option label="敬老关爱" value="敬老关爱" />
              <el-option label="环境保护" value="环境保护" />
              <el-option label="教育援助" value="教育援助" />
              <el-option label="医疗救助" value="医疗救助" />
              <el-option label="社区服务" value="社区服务" />
              <el-option label="其他" value="其他" />
            </el-select>
          </el-form-item>

          <el-form-item label="活动地点" prop="location">
            <el-input v-model="form.location" placeholder="请输入活动地点" />
          </el-form-item>

          <el-form-item label="活动时间">
            <el-date-picker
              v-model="form.dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              style="width: 100%;"
              :disabled-date="disabledDate"
            />
          </el-form-item>

          <el-form-item label="招募人数" prop="maxParticipants">
            <el-input-number v-model="form.maxParticipants" :min="1" :max="1000" />
          </el-form-item>

          <el-form-item label="预估时长">
            <el-input-number v-model="form.estimatedHours" :min="0.5" :max="168" :step="0.5" />
            <span style="margin-left: 10px; color: #909399;">小时</span>
          </el-form-item>

          <el-form-item label="活动描述" prop="description">
            <el-input 
              v-model="form.description" 
              type="textarea" 
              :rows="6" 
              placeholder="请详细描述活动内容、要求等信息"
            />
          </el-form-item>

          <el-form-item label="活动要求">
            <el-input 
              v-model="form.requirements" 
              type="textarea" 
              :rows="4" 
              placeholder="请输入对志愿者的要求（可选）"
            />
          </el-form-item>

          <el-form-item label="发布状态">
            <el-radio-group v-model="form.status">
              <el-radio value="draft">保存草稿</el-radio>
              <el-radio value="published">立即发布</el-radio>
            </el-radio-group>
          </el-form-item>

          <el-form-item>
            <el-button type="primary" @click="handleSubmit" :loading="submitting">
              {{ isEdit ? '保存修改' : '提交发布' }}
            </el-button>
            <el-button @click="handleCancel">取消</el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '@/utils/request'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()

const formRef = ref(null)
const submitting = ref(false)

const isEdit = computed(() => !!route.params.id)

const form = reactive({
  title: '',
  category: '',
  location: '',
  dateRange: [],
  maxParticipants: 20,
  estimatedHours: 4,
  description: '',
  requirements: '',
  status: 'published'
})

const rules = {
  title: [
    { required: true, message: '请输入活动标题', trigger: 'blur' },
    { min: 2, max: 100, message: '标题长度在 2 到 100 个字符', trigger: 'blur' }
  ],
  category: [
    { required: true, message: '请选择活动类别', trigger: 'change' }
  ],
  location: [
    { required: true, message: '请输入活动地点', trigger: 'blur' }
  ],
  maxParticipants: [
    { required: true, message: '请输入招募人数', trigger: 'blur' }
  ],
  description: [
    { required: true, message: '请输入活动描述', trigger: 'blur' },
    { min: 10, message: '描述至少 10 个字符', trigger: 'blur' }
  ]
}

const disabledDate = (time) => {
  return time.getTime() < Date.now() - 8.64e7
}

const fetchActivity = async () => {
  if (!isEdit.value) return
  
  try {
    const res = await request.get(`/activities/${route.params.id}`)
    if (res) {
      form.title = res.title || ''
      form.category = res.category || ''
      form.location = res.location || ''
      form.maxParticipants = res.maxParticipants || 20
      form.estimatedHours = res.estimatedHours || 4
      form.description = res.description || ''
      form.requirements = res.requirements || ''
      
      if (res.startDate && res.endDate) {
        form.dateRange = [new Date(res.startDate), new Date(res.endDate)]
      }
    }
  } catch (error) {
    ElMessage.error('获取活动信息失败')
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    try {
      const data = {
        title: form.title,
        category: form.category,
        location: form.location,
        maxParticipants: form.maxParticipants,
        estimatedHours: form.estimatedHours,
        description: form.description,
        requirements: form.requirements,
        status: form.status
      }

      if (form.dateRange && form.dateRange.length === 2) {
        data.startDate = form.dateRange[0]
        data.endDate = form.dateRange[1]
      }

      if (isEdit.value) {
        await request.put(`/activities/${route.params.id}`, data)
        ElMessage.success('活动更新成功')
      } else {
        await request.post('/activities', data)
        ElMessage.success('活动发布成功')
      }

      router.push('/org/activities')
    } catch (error) {
      ElMessage.error(error?.response?.data?.message || '操作失败')
    } finally {
      submitting.value = false
    }
  })
}

const handleCancel = () => {
  router.back()
}

onMounted(() => {
  fetchActivity()
})
</script>

<style scoped>
.activity-form-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.form-card {
  max-width: 1000px;
}
</style>
