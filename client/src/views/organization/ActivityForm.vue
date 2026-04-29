<template>
  <div class="activity-form-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">{{ isEdit ? '编辑活动' : '发布活动' }}</h1>
        <el-button @click="goBack">
          <el-icon><ArrowLeft /></el-icon>
          返回
        </el-button>
      </div>

      <el-card class="form-card">
        <el-form :model="form" :rules="rules" ref="formRef" label-width="140px">
          <el-form-item label="活动标题" prop="title">
            <el-input v-model="form.title" placeholder="请输入活动标题" maxlength="100" />
          </el-form-item>

          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="活动类别" prop="category">
                <el-select v-model="form.category" placeholder="请选择活动类别" style="width: 100%;">
                  <el-option label="敬老关爱" value="敬老关爱" />
                  <el-option label="环境保护" value="环境保护" />
                  <el-option label="教育援助" value="教育援助" />
                  <el-option label="医疗救助" value="医疗救助" />
                  <el-option label="社区服务" value="社区服务" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="招募人数" prop="maxParticipants">
                <el-input-number v-model="form.maxParticipants" :min="1" :max="1000" style="width: 100%;" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="开始时间" prop="startDate">
                <el-date-picker
                  v-model="form.startDate"
                  type="datetime"
                  placeholder="请选择开始时间"
                  style="width: 100%;"
                  value-format="YYYY-MM-DD HH:mm:ss"
                />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="结束时间" prop="endDate">
                <el-date-picker
                  v-model="form.endDate"
                  type="datetime"
                  placeholder="请选择结束时间"
                  style="width: 100%;"
                  value-format="YYYY-MM-DD HH:mm:ss"
                />
              </el-form-item>
            </el-col>
          </el-row>

          <el-form-item label="活动地点" prop="location">
            <el-input v-model="form.location" placeholder="请输入活动地点" maxlength="200" />
          </el-form-item>

          <el-form-item label="活动描述" prop="description">
            <el-input
              v-model="form.description"
              type="textarea"
              :rows="6"
              placeholder="请输入活动详细描述，包括活动内容、要求、注意事项等"
              maxlength="2000"
              show-word-limit
            />
          </el-form-item>

          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="负责人" prop="contactPerson">
                <el-input v-model="form.contactPerson" placeholder="请输入负责人姓名" maxlength="50" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="联系电话" prop="contactPhone">
                <el-input v-model="form.contactPhone" placeholder="请输入联系电话" maxlength="20" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-form-item label="报名截止时间" prop="deadline">
            <el-date-picker
              v-model="form.deadline"
              type="datetime"
              placeholder="请选择报名截止时间（留空则使用活动开始时间）"
              style="width: 100%;"
              value-format="YYYY-MM-DD HH:mm:ss"
            />
          </el-form-item>

          <el-form-item>
            <el-button type="primary" :loading="submitting" @click="handleSubmit">
              {{ isEdit ? '保存修改' : '发布活动' }}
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

const form = reactive({
  title: '',
  category: '',
  maxParticipants: 20,
  startDate: '',
  endDate: '',
  location: '',
  description: '',
  contactPerson: '',
  contactPhone: '',
  deadline: ''
})

const rules = {
  title: [
    { required: true, message: '请输入活动标题', trigger: 'blur' },
    { min: 5, max: 100, message: '标题长度在5-100个字符', trigger: 'blur' }
  ],
  category: [
    { required: true, message: '请选择活动类别', trigger: 'change' }
  ],
  maxParticipants: [
    { required: true, message: '请输入招募人数', trigger: 'blur' },
    { type: 'number', min: 1, message: '招募人数至少1人', trigger: 'blur' }
  ],
  startDate: [
    { required: true, message: '请选择开始时间', trigger: 'change' }
  ],
  endDate: [
    { required: true, message: '请选择结束时间', trigger: 'change' }
  ],
  location: [
    { required: true, message: '请输入活动地点', trigger: 'blur' }
  ],
  description: [
    { required: true, message: '请输入活动描述', trigger: 'blur' },
    { min: 20, message: '活动描述至少20个字符', trigger: 'blur' }
  ],
  contactPerson: [
    { required: true, message: '请输入负责人', trigger: 'blur' }
  ],
  contactPhone: [
    { required: true, message: '请输入联系电话', trigger: 'blur' }
  ]
}

const goBack = () => router.push('/org/activities')

const fetchActivity = async () => {
  if (!isEdit.value) return
  
  try {
    const res = await request.get(`/activities/${route.params.id}`)
    const activity = res.activity || res
    Object.assign(form, {
      title: activity.title || '',
      category: activity.category || '',
      maxParticipants: activity.maxParticipants || 20,
      startDate: activity.startDate || '',
      endDate: activity.endDate || '',
      location: activity.location || '',
      description: activity.description || '',
      contactPerson: activity.contactPerson || '',
      contactPhone: activity.contactPhone || '',
      deadline: activity.deadline || ''
    })
  } catch (error) {
    ElMessage.error('获取活动详情失败')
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
      await request.put(`/activities/${route.params.id}`, data)
      ElMessage.success('活动已更新')
    } else {
      await request.post('/activities', data)
      ElMessage.success('活动已发布')
    }

    router.push('/org/activities')
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '操作失败')
  } finally {
    submitting.value = false
  }
}

const handleSaveDraft = async () => {
  const data = {
    ...form,
    status: 'draft'
  }

  submitting.value = true
  try {
    await request.post('/activities', data)
    ElMessage.success('草稿已保存')
    router.push('/org/activities')
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '保存失败')
  } finally {
    submitting.value = false
  }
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
