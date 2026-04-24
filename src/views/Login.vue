<template>
  <div class="login-container">
    <div class="login-box">
      <div class="login-header">
        <h1>选课系统</h1>
        <p>Course Selection System</p>
      </div>
      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label class="form-label">用户角色</label>
          <select v-model="form.role" class="form-select">
            <option value="student">学生</option>
            <option value="teacher">教师</option>
          </select>
        </div>
        <div class="form-group">
          <label class="form-label">用户名</label>
          <input 
            type="text" 
            v-model="form.username" 
            class="form-input" 
            placeholder="请输入用户名"
            required
          />
        </div>
        <div class="form-group">
          <label class="form-label">密码</label>
          <input 
            type="password" 
            v-model="form.password" 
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
      <div class="login-footer">
        <p>测试账号：</p>
        <p>学生: student1 / 123456</p>
        <p>教师: teacher1 / 123456</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../store/user'

const router = useRouter()
const userStore = useUserStore()

const form = ref({
  role: 'student',
  username: '',
  password: ''
})

const loading = ref(false)

onMounted(() => {
  userStore.checkAuth()
})

const handleLogin = async () => {
  if (!form.value.username || !form.value.password) {
    showToast('请输入用户名和密码', 'error')
    return
  }

  loading.value = true
  try {
    const result = await window.electronAPI.login(
      form.value.username,
      form.value.password,
      form.value.role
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
    showToast('登录失败，请重试', 'error')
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
  width: 400px;
  background-color: var(--white);
  border-radius: 8px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
  padding: 40px;
}

.login-header {
  text-align: center;
  margin-bottom: 30px;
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

.login-footer {
  margin-top: 30px;
  padding-top: 20px;
  border-top: 1px solid var(--border-color);
  text-align: center;
  font-size: 12px;
  color: var(--text-placeholder);
}

.login-footer p {
  margin-bottom: 4px;
}
</style>
