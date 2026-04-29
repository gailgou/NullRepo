<template>
  <div class="org-register-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">组织入驻申请</h1>
        <p class="page-desc">申请成为公益组织，发布活动、接收捐赠</p>
      </div>

      <el-card class="form-card">
        <div class="form-header">
          <el-alert title="入驻须知" type="info" :closable="false">
            <template #default>
              <ul class="notice-list">
                <li>请如实填写组织信息，我们将在1-3个工作日内完成审核</li>
                <li>审核通过后，您将可以发布公益活动、接收捐赠等</li>
                <li>如有问题，请联系平台客服</li>
              </ul>
            </template>
          </el-alert>
        </div>

        <el-divider content-position="left">基本信息</el-divider>

        <el-form :model="form" :rules="rules" ref="formRef" label-width="140px">
          <el-form-item label="组织名称" prop="name">
            <el-input v-model="form.name" placeholder="请输入组织全称" maxlength="100" />
          </el-form-item>

          <el-form-item label="组织简介" prop="description">
            <el-input
              v-model="form.description"
              type="textarea"
              :rows="4"
              placeholder="请输入组织简介，包括组织宗旨、业务范围等"
              maxlength="500"
              show-word-limit
            />
          </el-form-item>

          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="负责人姓名" prop="contactPerson">
                <el-input v-model="form.contactPerson" placeholder="请输入负责人姓名" maxlength="50" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="联系电话" prop="contactPhone">
                <el-input v-model="form.contactPhone" placeholder="请输入联系电话" maxlength="20" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-form-item label="电子邮箱" prop="contactEmail">
            <el-input v-model="form.contactEmail" placeholder="请输入电子邮箱" maxlength="100" />
          </el-form-item>

          <el-form-item label="组织地址" prop="address">
            <el-input v-model="form.address" placeholder="请输入组织详细地址" maxlength="200" />
          </el-form-item>

          <el-form-item label="官方网站" prop="website">
            <el-input v-model="form.website" placeholder="请输入官方网站（可选）" maxlength="200" />
          </el-form-item>

          <el-divider content-position="left">资质证明</el-divider>

          <el-form-item label="营业执照/资质编号">
            <el-input v-model="form.certNumber" placeholder="请输入资质编号" maxlength="50" />
          </el-form-item>

          <el-form-item label="资质类型">
            <el-select v-model="form.certType" placeholder="请选择资质类型" style="width: 200px;">
              <el-option label="营业执照" value="营业执照" />
              <el-option label="社会团体法人登记证书" value="社会团体法人登记证书" />
              <el-option label="民办非企业单位登记证书" value="民办非企业单位登记证书" />
              <el-option label="基金会法人登记证书" value="基金会法人登记证书" />
              <el-option label="其他" value="其他" />
            </el-select>
          </el-form-item>

          <el-divider content-position="left">账号信息</el-divider>

          <el-form-item label="登录账号" prop="username">
            <el-input v-model="form.username" placeholder="请输入登录账号（4-20个字符）" maxlength="20" />
            <div class="form-tip">登录账号将用于组织管理后台登录，请妥善保管</div>
          </el-form-item>

          <el-form-item label="登录密码" prop="password">
            <el-input v-model="form.password" type="password" placeholder="请输入登录密码（6-20个字符）" maxlength="20" show-password />
          </el-form-item>

          <el-form-item label="确认密码" prop="confirmPassword">
            <el-input v-model="form.confirmPassword" type="password" placeholder="请再次输入密码" maxlength="20" show-password />
          </el-form-item>

          <el-form-item>
            <el-button type="primary" :loading="submitting" @click="handleSubmit" size="large">
              提交申请
            </el-button>
            <el-button @click="goBack" size="large">
              取消
            </el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/utils/request'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()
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
  certNumber: '',
  certType: '',
  username: '',
  password: '',
  confirmPassword: ''
})

const validatePass = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请输入密码'))
  } else if (value.length < 6) {
    callback(new Error('密码长度不能少于6位'))
  } else {
    if (form.confirmPassword !== '') {
      formRef.value.validateField('confirmPassword', () => {})
    }
    callback()
  }
}

const validatePass2 = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请再次输入密码'))
  } else if (value !== form.password) {
    callback(new Error('两次输入密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  name: [
    { required: true, message: '请输入组织名称', trigger: 'blur' },
    { min: 2, max: 100, message: '组织名称长度在2-100个字符', trigger: 'blur' }
  ],
  description: [
    { required: true, message: '请输入组织简介', trigger: 'blur' },
    { min: 20, message: '组织简介至少20个字符', trigger: 'blur' }
  ],
  contactPerson: [
    { required: true, message: '请输入负责人姓名', trigger: 'blur' }
  ],
  contactPhone: [
    { required: true, message: '请输入联系电话', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号码', trigger: 'blur' }
  ],
  contactEmail: [
    { required: true, message: '请输入电子邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ],
  address: [
    { required: true, message: '请输入组织地址', trigger: 'blur' }
  ],
  username: [
    { required: true, message: '请输入登录账号', trigger: 'blur' },
    { min: 4, max: 20, message: '账号长度在4-20个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, validator: validatePass, trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, validator: validatePass2, trigger: 'blur' }
  ]
}

const goBack = () => router.push('/home')

const handleSubmit = async () => {
  try {
    await formRef.value.validate()
  } catch {
    return
  }

  submitting.value = true
  try {
    const data = {
      name: form.name,
      description: form.description,
      contactPerson: form.contactPerson,
      contactPhone: form.contactPhone,
      contactEmail: form.contactEmail,
      address: form.address,
      website: form.website || undefined,
      certification: form.certNumber ? [
        {
          type: form.certType || '其他',
          number: form.certNumber
        }
      ] : undefined,
      username: form.username,
      password: form.password
    }

    const res = await request.post('/organizations/register', data)
    
    ElMessage.success('入驻申请已提交，请等待审核')
    router.push('/home')
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '提交失败')
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.org-register-page {
  min-height: 100%;
  padding: 30px 0;
}

.page-header {
  text-align: center;
  margin-bottom: 30px;
}

.page-header .page-title {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 10px 0;
}

.page-header .page-desc {
  font-size: 14px;
  color: #909399;
  margin: 0;
}

.form-card {
  max-width: 800px;
  margin: 0 auto;
}

.form-header {
  margin-bottom: 30px;
}

.notice-list {
  margin: 10px 0 0 0;
  padding-left: 20px;
}

.notice-list li {
  margin-bottom: 5px;
  font-size: 13px;
  color: #606266;
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
}
</style>
