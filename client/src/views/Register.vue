<template>
  <div class="register-container">
    <div class="register-wrapper">
      <div class="register-left">
        <div class="logo" @click="goHome">
          <el-icon size="64" color="#fff"><Promotion /></el-icon>
          <h1>公益志愿平台</h1>
        </div>
        <p class="slogan">加入我们，传递爱心</p>
        <div class="benefits">
          <div class="benefit-item">
            <el-icon size="20"><Check /></el-icon>
            <span>参与各类公益活动</span>
          </div>
          <div class="benefit-item">
            <el-icon size="20"><Check /></el-icon>
            <span>记录志愿服务时长</span>
          </div>
          <div class="benefit-item">
            <el-icon size="20"><Check /></el-icon>
            <span>发布和对接帮扶需求</span>
          </div>
          <div class="benefit-item">
            <el-icon size="20"><Check /></el-icon>
            <span>公益物资捐赠对接</span>
          </div>
        </div>
      </div>
      <div class="register-right">
        <h2 class="register-title">创建账号</h2>
        <p class="register-desc">请选择您的身份类型</p>
        
        <el-tabs v-model="activeTab" class="role-tabs">
          <el-tab-pane label="志愿者" name="volunteer">
            <p class="tab-desc">个人用户，可参与公益活动、捐赠物资、发布需求</p>
          </el-tab-pane>
          <el-tab-pane label="公益组织" name="organization">
            <p class="tab-desc">可发布公益活动、接收捐赠、对接需求（需管理员审核）</p>
          </el-tab-pane>
        </el-tabs>
        
        <el-form 
          ref="registerFormRef" 
          :model="registerForm" 
          :rules="registerRules"
          class="register-form"
          label-width="100px"
        >
          <el-form-item label="用户名" prop="username">
            <el-input 
              v-model="registerForm.username" 
              placeholder="请输入用户名"
              size="large"
            />
          </el-form-item>
          
          <el-form-item label="真实姓名" prop="realName">
            <el-input 
              v-model="registerForm.realName" 
              placeholder="请输入真实姓名"
              size="large"
            />
          </el-form-item>
          
          <el-form-item label="邮箱" prop="email">
            <el-input 
              v-model="registerForm.email" 
              placeholder="请输入邮箱地址"
              size="large"
            />
          </el-form-item>
          
          <el-form-item label="手机号" prop="phone">
            <el-input 
              v-model="registerForm.phone" 
              placeholder="请输入手机号码"
              size="large"
            />
          </el-form-item>
          
          <el-form-item label="密码" prop="password">
            <el-input 
              v-model="registerForm.password" 
              type="password"
              placeholder="请输入密码（至少6位）"
              size="large"
              show-password
            />
          </el-form-item>
          
          <el-form-item label="确认密码" prop="confirmPassword">
            <el-input 
              v-model="registerForm.confirmPassword" 
              type="password"
              placeholder="请再次输入密码"
              size="large"
              show-password
            />
          </el-form-item>
          
          <el-form-item>
            <el-button 
              type="primary" 
              size="large" 
              :loading="loading"
              @click="handleRegister"
              style="width: 100%"
            >
              注册
            </el-button>
          </el-form-item>
        </el-form>
        
        <div class="register-footer">
          <span>已有账号？</span>
          <router-link to="/login" class="login-link">立即登录</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import { Promotion, Check } from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const activeTab = ref('volunteer')
const registerFormRef = ref(null)
const loading = ref(false)

const registerForm = reactive({
  username: '',
  realName: '',
  email: '',
  phone: '',
  password: '',
  confirmPassword: '',
  role: computed(() => activeTab.value)
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== registerForm.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度为3-20个字符', trigger: 'blur' }
  ],
  realName: [
    { required: true, message: '请输入真实姓名', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const goHome = () => router.push('/home')

const handleRegister = async () => {
  if (!registerFormRef.value) return
  
  await registerFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        const { confirmPassword, ...registerData } = registerForm
        await userStore.register(registerData)
        ElMessage.success('注册成功')
        
        const loginData = {
          username: registerForm.username,
          password: registerForm.password
        }
        await userStore.login(loginData)
        ElMessage.success('自动登录成功')
        
        router.push('/home')
      } catch (error) {
        console.error('注册失败:', error)
      } finally {
        loading.value = false
      }
    }
  })
}
</script>

<style scoped>
.register-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.register-wrapper {
  width: 100%;
  max-width: 1100px;
  background: #fff;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  display: flex;
}

.register-left {
  width: 40%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 50px 40px;
  display: flex;
  flex-direction: column;
  color: #fff;
}

.logo {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 20px;
  cursor: pointer;
}

.logo h1 {
  font-size: 28px;
  margin: 0;
  font-weight: 600;
}

.slogan {
  font-size: 16px;
  opacity: 0.9;
  margin-bottom: 40px;
}

.benefits {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.benefit-item {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  opacity: 0.9;
}

.register-right {
  flex: 1;
  padding: 50px 50px;
}

.register-title {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 10px 0;
}

.register-desc {
  color: #909399;
  margin: 0 0 20px 0;
  font-size: 14px;
}

.role-tabs {
  margin-bottom: 20px;
}

.tab-desc {
  font-size: 12px;
  color: #909399;
  margin: 10px 0 0 0;
}

.register-form {
  margin-bottom: 20px;
}

.register-footer {
  text-align: center;
  color: #909399;
  font-size: 14px;
}

.login-link {
  color: #409eff;
  text-decoration: none;
  font-weight: 500;
  margin-left: 5px;
}

.login-link:hover {
  text-decoration: underline;
}

@media (max-width: 900px) {
  .register-wrapper {
    flex-direction: column;
  }
  
  .register-left {
    width: 100%;
    padding: 30px;
  }
  
  .register-right {
    padding: 40px 30px;
  }
}
</style>
