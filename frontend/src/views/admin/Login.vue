<template>
  <div style="min-height: 100vh; display: flex; align-items: center; justify-content: center; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
    <div class="card" style="width: 400px; padding: 40px;">
      <div style="text-align: center; margin-bottom: 30px;">
        <h2 style="font-size: 24px; color: #303133; margin-bottom: 8px;">管理后台</h2>
        <p style="color: #909399; font-size: 14px;">请输入管理员账号密码</p>
      </div>
      
      <el-form :model="form" :rules="rules" ref="formRef">
        <el-form-item prop="username">
          <el-input
            v-model="form.username"
            placeholder="用户名"
            size="large"
            prefix-icon="User"
          />
        </el-form-item>
        
        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="密码"
            size="large"
            prefix-icon="Lock"
            @keyup.enter="handleLogin"
          />
        </el-form-item>
        
        <el-form-item>
          <el-button
            type="primary"
            size="large"
            :loading="loading"
            @click="handleLogin"
            style="width: 100%;"
          >
            登录
          </el-button>
        </el-form-item>
      </el-form>
      
      <div style="text-align: center; margin-top: 20px;">
        <el-button type="text" @click="goHome">返回首页</el-button>
      </div>
      
      <el-alert
        title="测试账号"
        type="info"
        style="margin-top: 20px;"
      >
        <template #default>
          <p>用户名: admin</p>
          <p>密码: admin123</p>
        </template>
      </el-alert>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { adminLogin } from '@/api/auth'

const router = useRouter()
const userStore = useUserStore()

const formRef = ref(null)
const loading = ref(false)

const form = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const goHome = () => {
  router.push('/home')
}

const handleLogin = async () => {
  await formRef.value.validate()
  
  loading.value = true
  try {
    await userStore.adminLogin(form.username, form.password)
    ElMessage.success('登录成功')
    router.push('/admin')
  } catch (error) {
    console.error('登录失败:', error)
  } finally {
    loading.value = false
  }
}
</script>
