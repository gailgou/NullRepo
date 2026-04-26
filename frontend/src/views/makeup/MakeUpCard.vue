<template>
  <div class="makeup-card">
    <el-card>
      <template #header>
        <span>补卡申请</span>
      </template>

      <el-form
        :model="form"
        :rules="rules"
        ref="formRef"
        label-width="100px"
        style="max-width: 600px"
      >
        <el-form-item label="日期" prop="date">
          <el-date-picker
            v-model="form.date"
            type="date"
            placeholder="请选择日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>

        <el-form-item label="补卡类型" prop="type">
          <el-radio-group v-model="form.type">
            <el-radio value="clock_in">上班打卡</el-radio>
            <el-radio value="clock_out">下班打卡</el-radio>
            <el-radio value="both">全天</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item
          v-if="form.type === 'clock_in' || form.type === 'both'"
          label="申请上班时间"
          prop="proposedClockInTime"
        >
          <el-date-picker
            v-model="form.proposedClockInTime"
            type="datetime"
            placeholder="请选择上班打卡时间"
            format="YYYY-MM-DD HH:mm:ss"
            value-format="YYYY-MM-DD HH:mm:ss"
            style="width: 100%"
          />
        </el-form-item>

        <el-form-item
          v-if="form.type === 'clock_out' || form.type === 'both'"
          label="申请下班时间"
          prop="proposedClockOutTime"
        >
          <el-date-picker
            v-model="form.proposedClockOutTime"
            type="datetime"
            placeholder="请选择下班打卡时间"
            format="YYYY-MM-DD HH:mm:ss"
            value-format="YYYY-MM-DD HH:mm:ss"
            style="width: 100%"
          />
        </el-form-item>

        <el-form-item label="异常原因" prop="reason">
          <el-input
            v-model="form.reason"
            type="textarea"
            placeholder="请详细说明补卡原因"
            :rows="4"
          />
        </el-form-item>

        <el-form-item label="佐证材料">
          <el-upload
            v-model:file-list="fileList"
            multiple
            :limit="5"
            list-type="text"
            :auto-upload="false"
            :on-exceed="handleExceed"
          >
            <template #trigger>
              <el-button type="primary">选择文件</el-button>
            </template>
            <template #tip>
              <div class="el-upload__tip">
                支持jpg、png、gif、pdf、doc、docx格式，最多上传5个文件
              </div>
            </template>
          </el-upload>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :loading="submitting" @click="handleSubmit">
            提交申请
          </el-button>
          <el-button @click="resetForm">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useRouter } from 'vue-router'
import { makeUpCardApi } from '@/api'

const router = useRouter()
const formRef = ref(null)
const submitting = ref(false)
const fileList = ref([])

const form = reactive({
  date: '',
  type: 'clock_in',
  proposedClockInTime: '',
  proposedClockOutTime: '',
  reason: ''
})

const rules = {
  date: [
    { required: true, message: '请选择日期', trigger: 'change' }
  ],
  type: [
    { required: true, message: '请选择补卡类型', trigger: 'change' }
  ],
  reason: [
    { required: true, message: '请填写异常原因', trigger: 'blur' },
    { min: 10, message: '原因描述至少10个字符', trigger: 'blur' }
  ]
}

const handleExceed = (files, uploadFiles) => {
  ElMessage.warning('最多只能上传5个文件')
}

const resetForm = () => {
  formRef.value?.resetFields()
  fileList.value = []
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  await ElMessageBox.confirm('确认提交补卡申请吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })

  submitting.value = true
  try {
    const data = {
      date: form.date,
      type: form.type,
      reason: form.reason
    }

    if (form.type === 'clock_in' || form.type === 'both') {
      data.proposedClockInTime = form.proposedClockInTime
    }

    if (form.type === 'clock_out' || form.type === 'both') {
      data.proposedClockOutTime = form.proposedClockOutTime
    }

    if (fileList.value.length > 0) {
      data.evidence = fileList.value.map(item => item.raw)
    }

    await makeUpCardApi.create(data)
    ElMessage.success('补卡申请提交成功')
    router.push('/my-makeup-cards')
  } catch (error) {
    console.error('Submit makeup card error:', error)
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.makeup-card {
  padding: 0;
}
</style>
