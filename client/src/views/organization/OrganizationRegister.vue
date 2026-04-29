<template>
  <div class="org-register-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">公益组织入驻</h1>
        <p class="page-desc">申请成为平台认证的公益组织</p>
      </div>

      <div class="form-container">
        <el-card class="form-card">
          <el-form 
            ref="formRef" 
            :model="form" 
            :rules="rules" 
            label-width="130px"
            label-position="left"
          >
            <el-divider content-position="left">基本信息</el-divider>

            <el-form-item label="组织名称" prop="name">
              <el-input v-model="form.name" placeholder="请输入组织全称" />
            </el-form-item>

            <el-form-item label="组织简介" prop="description">
              <el-input 
                v-model="form.description" 
                type="textarea" 
                :rows="4" 
                placeholder="请详细介绍组织的宗旨、业务范围等"
              />
            </el-form-item>

            <el-divider content-position="left">联系方式</el-divider>

            <el-form-item label="联系人姓名" prop="contactPerson">
              <el-input v-model="form.contactPerson" placeholder="请输入联系人姓名" />
            </el-form-item>

            <el-form-item label="联系电话" prop="contactPhone">
              <el-input v-model="form.contactPhone" placeholder="请输入联系电话" />
            </el-form-item>

            <el-form-item label="联系邮箱">
              <el-input v-model="form.contactEmail" placeholder="请输入联系邮箱（可选）" />
            </el-form-item>

            <el-form-item label="组织地址" prop="address">
              <el-input v-model="form.address" placeholder="请输入组织详细地址" />
            </el-form-item>

            <el-form-item label="官方网站">
              <el-input v-model="form.website" placeholder="请输入组织官网地址（可选）" />
            </el-form-item>

            <el-divider content-position="left">资质证明</el-divider>

            <el-form-item label="营业执照/资质">
              <div class="cert-form">
                <el-row :gutter="10" style="margin-bottom: 10px;" v-for="(cert, index) in form.certification" :key="index">
                  <el-col :span="10">
                    <el-input v-model="cert.type" placeholder="证件类型" />
                  </el-col>
                  <el-col :span="10">
                    <el-input v-model="cert.number" placeholder="证件编号" />
                  </el-col>
                  <el-col :span="4">
                    <el-button type="danger" icon="Delete" circle @click="removeCert(index)" :disabled="form.certification.length <= 1" />
                  </el-col>
                </el-row>
                <el-button type="primary" text @click="addCert">
                  <el-icon><Plus /></el-icon>
                  添加资质证明
                </el-button>
              </div>
            </el-form-item>

            <el-divider content-position="left">入驻协议</el-divider>

            <el-form-item prop="agreed">
              <el-checkbox v-model="form.agreed">
                我已阅读并同意<a href="javascript:;">《公益组织入驻协议》</a>
              </el-checkbox>
            </el-form-item>

            <el-form-item>
              <el-button type="primary" size="large" @click="handleSubmit" :loading="submitting">
                提交入驻申请
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/utils/request'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()

const formRef = ref(null)
const submitting = ref(false)

const form = reactive({
  name: '',
  description: '',
  contactPerson: '',
  contactPhone: '',
  contactEmail: '',
  address: '',
  website: '',
  certification: [
    { type: '', number: '' }
  ],
  agreed: false
})

const rules = {
  name: [
    { required: true, message: '请输入组织名称', trigger: 'blur' },
    { min: 2, max: 100, message: '名称长度在 2 到 100 个字符', trigger: 'blur' }
  ],
  description: [
    { required: true, message: '请输入组织简介', trigger: 'blur' },
    { min: 20, message: '简介至少 20 个字符', trigger: 'blur' }
  ],
  contactPerson: [
    { required: true, message: '请输入联系人姓名', trigger: 'blur' }
  ],
  contactPhone: [
    { required: true, message: '请输入联系电话', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }
  ],
  address: [
    { required: true, message: '请输入组织地址', trigger: 'blur' }
  ],
  agreed: [
    { validator: (rule, value, callback) => {
      if (!value) {
        callback(new Error('请先阅读并同意入驻协议'))
      } else {
        callback()
      }
    }, trigger: 'change' }
  ]
}

const addCert = () => {
  form.certification.push({ type: '', number: '' })
}

const removeCert = (index) => {
  if (form.certification.length > 1) {
    form.certification.splice(index, 1)
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    try {
      const data = {
        name: form.name,
        description: form.description,
        contactPerson: form.contactPerson,
        contactPhone: form.contactPhone,
        address: form.address
      }

      if (form.contactEmail) data.contactEmail = form.contactEmail
      if (form.website) data.website = form.website
      if (form.certification.some(c => c.type || c.number)) {
        data.certification = form.certification.filter(c => c.type || c.number)
      }

      await request.post('/organizations/register', data)
      ElMessage.success('入驻申请提交成功，请等待管理员审核')
      router.push('/org/dashboard')
    } catch (error) {
      ElMessage.error(error?.response?.data?.message || '提交失败，请重试')
    } finally {
      submitting.value = false
    }
  })
}

onMounted(() => {
  console.log('组织入驻页面加载')
})
</script>

<style scoped>
.org-register-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.form-container {
  max-width: 900px;
  margin: 0 auto;
}

.form-card {
  margin-bottom: 0;
}

.cert-form {
  width: 100%;
}
</style>
