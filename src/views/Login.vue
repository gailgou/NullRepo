<template>
  <div class="login-container">
    <div class="login-box">
      <div class="login-header">
        <h1>选课系统</h1>
        <p>Course Selection System</p>
      </div>
      
      <div class="tab-header">
        <button 
          class="tab-btn" 
          :class="{ active: activeTab === 'login' }"
          @click="activeTab = 'login'"
        >
          登录
        </button>
        <button 
          class="tab-btn" 
          :class="{ active: activeTab === 'register' }"
          @click="activeTab = 'register'"
        >
          注册
        </button>
      </div>

      <!-- 登录表单 -->
      <form v-if="activeTab === 'login'" @submit.prevent="handleLogin">
        <div class="form-group">
          <label class="form-label">用户角色</label>
          <select v-model="loginForm.role" class="form-select">
            <option value="student">学生</option>
            <option value="teacher">教师</option>
          </select>
        </div>
        <div class="form-group">
          <label class="form-label">用户名</label>
          <input 
            type="text" 
            v-model="loginForm.username" 
            class="form-input" 
            placeholder="请输入用户名"
            required
          />
        </div>
        <div class="form-group">
          <label class="form-label">密码</label>
          <input 
            type="password" 
            v-model="loginForm.password" 
            class="form-input" 
            placeholder="请输入密码"
            required
          />
        </div>
        <div class="form-group">
          <button type="submit" class="btn btn-primary" style="width: 100%;" :disabled="loading">
            {{ loading ? '登录中...' : '登录' }}
          </button>
        </div>
      </form>

      <!-- 注册表单 -->
      <form v-else @submit.prevent="handleRegister">
        <div class="form-group">
          <label class="form-label">用户角色</label>
          <select v-model="registerForm.role" class="form-select">
            <option value="student">学生</option>
            <option value="teacher">教师</option>
          </select>
        </div>
        <div class="form-group">
          <label class="form-label">用户名</label>
          <input 
            type="text" 
            v-model="registerForm.username" 
            class="form-input" 
            placeholder="请输入用户名"
            required
          />
        </div>
        <div class="form-group">
          <label class="form-label">姓名</label>
          <input 
            type="text" 
            v-model="registerForm.name" 
            class="form-input" 
            placeholder="请输入真实姓名"
            required
          />
        </div>
        <div class="form-group">
          <label class="form-label">密码</label>
          <input 
            type="password" 
            v-model="registerForm.password" 
            class="form-input" 
            placeholder="请输入密码"
            required
          />
        </div>
        <div class="form-group">
          <label class="form-label">确认密码</label>
          <input 
            type="password" 
            v-model="registerForm.confirmPassword" 
            class="form-input" 
            placeholder="请再次输入密码"
            required
          />
        </div>
        <div class="form-group">
          <button type="submit" class="btn btn-primary" style="width: 100%;" :disabled="loading">
            {{ loading ? '注册中...' : '注册' }}
          </button>
        </div>
      </form>

      <div class="login-footer">
        <p v-if="activeTab === 'login'">测试账号：</p>
        <p v-if="activeTab === 'login'">学生: student1 / 123456</p>
        <p v-if="activeTab === 'login'">教师: teacher1 / 123456</p>
        <p v-else>注册成功后即可登录使用系统</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../store/user'
import { api } from '../utils/api'

const router = useRouter()
const userStore = useUserStore()

const activeTab = ref('login')
const loading = ref(false)

const loginForm = ref({
  role: 'student',
  username: '',
  password: ''
})

const registerForm = ref({
  role: 'student',
  username: '',
  name: '',
  password: '',
  confirmPassword: ''
})

onMounted(() => {
  userStore.checkAuth()
})

const handleLogin = async () => {
  if (!loginForm.value.username || !loginForm.value.password) {
    showToast('请输入用户名和密码', 'error')
    return
  }

  loading.value = true
  try {
    const result = await api.login(
      loginForm.value.username,
      loginForm.value.password,
      loginForm.value.role
    )

    if (result.success) {
      userStore.login(result.user)
      showToast('登录成功', 'success')
      if (result.user.role === 'student') {
        router.push('/student/courses')
      } else {
        router.push('/teacher/courses')
      }
    } else {
      showToast(result.message, 'error')
    }
  } catch (error) {
    console.error('Login error:', error)
    showToast('登录失败，请重试', 'error')
  } finally {
    loading.value = false
  }
}

const handleRegister = async () => {
  if (!registerForm.value.username || !registerForm.value.password || !registerForm.value.name) {
    showToast('请填写完整信息', 'error')
    return
  }

  if (registerForm.value.password !== registerForm.value.confirmPassword) {
    showToast('两次输入的密码不一致', 'error')
    return
  }

  if (registerForm.value.password.length < 6) {
    showToast('密码长度至少6位', 'error')
    return
  }

  loading.value = true
  try {
    const result = await api.register(
      registerForm.value.username,
      registerForm.value.password,
      registerForm.value.name,
      registerForm.value.role
    )

    if (result.success) {
      showToast('注册成功，请登录', 'success')
      activeTab.value = 'login'
      loginForm.value = {
        role: registerForm.value.role,
        username: registerForm.value.username,
        password: ''
      }
      registerForm.value = {
        role: 'student',
        username: '',
        name: '',
        password: '',
        confirmPassword: ''
      }
    } else {
      showToast(result.message, 'error')
    }
  } catch (error) {
    console.error('Register error:', error)
    showToast('注册失败，请重试', 'error')
  } finally {
    loading.value = false
  }
}

const showToast = (message, type) => {
  const existingToast = document.querySelector('.toast')
  if (existingToast) {
    existingToast.remove()
  }

  const toast = document.createElement('div')
  toast.className = `toast toast-${type}`
  toast.textContent = message
  document.body.appendChild(toast)

  setTimeout(() => {
    toast.remove()
  }, 3000)
}
</script>

<style scoped>
.login-container {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-box {
  width: 420px;
  background-color: var(--white);
  border-radius: 8px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
  padding: 40px;
}

.login-header {
  text-align: center;
  margin-bottom: 24px;
}

.login-header h1 {
  font-size: 28px;
  color: var(--text-color);
  margin-bottom: 8px;
}

.login-header p {
  font-size: 14px;
  color: var(--text-secondary);
}

.tab-header {
  display: flex;
  margin-bottom: 24px;
  border-bottom: 2px solid var(--border-color);
}

.tab-btn {
  flex: 1;
  padding: 12px 16px;
  font-size: 16px;
  border: none;
  background: none;
  cursor: pointer;
  color: var(--text-secondary);
  border-bottom: 2px solid transparent;
  margin-bottom: -2px;
  transition: all 0.3s;
}

.tab-btn:hover {
  color: var(--primary-color);
}

.tab-btn.active {
  color: var(--primary-color);
  border-bottom-color: var(--primary-color);
  font-weight: 600;
}

.login-footer {
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid var(--border-color);
  text-align: center;
  font-size: 12px;
  color: var(--text-placeholder);
}

.login-footer p {
  margin-bottom: 4px;
}

.login-footer p:last-child {
  margin-bottom: 0;
}
</style>
