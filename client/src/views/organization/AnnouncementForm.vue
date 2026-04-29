<template>
  <div class="announcement-form-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">{{ isEdit ? '编辑公示' : '发布公示' }}</h1>
      </div>

      <el-card class="form-card">
        <el-form 
          ref="formRef" 
          :model="form" 
          :rules="rules" 
          label-width="100px"
          label-position="left"
          style="max-width: 800px;"
        >
          <el-form-item label="公示标题" prop="title">
            <el-input v-model="form.title" placeholder="请输入公示标题" />
          </el-form-item>

          <el-form-item label="公示类型" prop="type">
            <el-select v-model="form.type" placeholder="请选择公示类型" style="width: 100%;">
              <el-option label="捐赠公示" value="donation" />
              <el-option label="活动公示" value="activity" />
              <el-option label="财务公示" value="financial" />
              <el-option label="一般公示" value="general" />
            </el-select>
          </el-form-item>

          <el-form-item label="关联捐赠">
            <el-select v-model="form.relatedDonation" placeholder="选择关联的捐赠（可选）" style="width: 100%;" clearable>
              <el-option label="2024年第一季度物资捐赠" value="donation1" />
              <el-option label="爱心企业助学资金" value="donation2" />
            </el-select>
          </el-form-item>

          <el-form-item label="关联活动">
            <el-select v-model="form.relatedActivity" placeholder="选择关联的活动（可选）" style="width: 100%;" clearable>
              <el-option label="敬老院关爱活动" value="activity1" />
              <el-option label="社区环境清洁日" value="activity2" />
            </el-select>
          </el-form-item>

          <el-form-item label="公示内容" prop="content">
            <el-input 
              v-model="form.content" 
              type="textarea" 
              :rows="10" 
              placeholder="请详细填写公示内容"
            />
          </el-form-item>

          <el-form-item label="附件">
            <el-upload
              action="#"
              multiple
              :limit="3"
              :auto-upload="false"
              list-type="text"
            >
              <el-button type="primary" link>
                <el-icon><Upload /></el-icon>
                点击上传附件
              </el-button>
              <template #tip>
                <div class="el-upload__tip">
                  支持 jpg、png、pdf 格式，最多上传 3 个文件
                </div>
              </template>
            </el-upload>
          </el-form-item>

          <el-form-item>
            <el-button type="primary" @click="handleSubmit" :loading="submitting">
              发布公示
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
import { Upload } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()

const formRef = ref(null)
const submitting = ref(false)

const isEdit = computed(() => !!route.params.id)

const form = reactive({
  title: '',
  type: '',
  relatedDonation: '',
  relatedActivity: '',
  content: ''
})

const rules = {
  title: [
    { required: true, message: '请输入公示标题', trigger: 'blur' },
    { min: 2, max: 100, message: '标题长度在 2 到 100 个字符', trigger: 'blur' }
  ],
  type: [
    { required: true, message: '请选择公示类型', trigger: 'change' }
  ],
  content: [
    { required: true, message: '请输入公示内容', trigger: 'blur' },
    { min: 10, message: '内容至少 10 个字符', trigger: 'blur' }
  ]
}

const fetchAnnouncement = async () => {
  if (!isEdit.value) return
  console.log('编辑模式，获取公示信息')
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    try {
      const data = {
        title: form.title,
        type: form.type,
        content: form.content
      }

      if (form.relatedDonation) data.relatedDonation = form.relatedDonation
      if (form.relatedActivity) data.relatedActivity = form.relatedActivity

      await request.post('/announcements', data)
      ElMessage.success('公示发布成功')
      router.push('/org/announcements')
    } catch (error) {
      ElMessage.error(error?.response?.data?.message || '发布失败')
    } finally {
      submitting.value = false
    }
  })
}

const handleCancel = () => {
  router.back()
}

onMounted(() => {
  fetchAnnouncement()
})
</script>

<style scoped>
.announcement-form-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.form-card {
  max-width: 1000px;
}
</style>
