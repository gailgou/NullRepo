<template>
  <div class="register">
    <nav class="navbar">
      <div class="container">
        <router-link to="/" class="navbar-brand">本地商户引流平台</router-link>
      </div>
    </nav>

    <div class="container">
      <div class="row">
        <div class="col" style="max-width: 400px; margin: 0 auto;">
          <div class="card">
            <h2 class="text-center mb-20">用户注册</h2>
            <form @submit.prevent="handleRegister">
              <div class="form-group">
                <label for="username">用户名</label>
                <input
                  id="username"
                  v-model="form.username"
                  type="text"
                  placeholder="请输入用户名（3-50个字符）"
                  required
                />
              </div>

              <div class="form-group">
                <label for="email">邮箱</label>
                <input
                  id="email"
                  v-model="form.email"
                  type="email"
                  placeholder="请输入邮箱"
                  required
                />
              </div>

              <div class="form-group">
                <label for="phone">手机号（可选）</label>
                <input
                  id="phone"
                  v-model="form.phone"
                  type="tel"
                  placeholder="请输入手机号"
                />
              </div>

              <div class="form-group">
                <label for="password">密码</label>
                <input
                  id="password"
                  v-model="form.password"
                  type="password"
                  placeholder="请输入密码（6-100个字符）"
                  required
                />
              </div>

              <div class="form-group">
                <label for="confirmPassword">确认密码</label>
                <input
                  id="confirmPassword"
                  v-model="form.confirmPassword"
                  type="password"
                  placeholder="请再次输入密码"
                  required
                />
              </div>

              <div v-if="error" class="error mb-10">{{ error }}</div>

              <div class="form-group text-center">
                <button type="submit" class="btn" :disabled="loading">
                  {{ loading ? '注册中...' : '注册' }}
                </button>
              </div>

              <div class="text-center">
                已有账号？<router-link to="/login">立即登录</router-link>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

const form = ref({
  username: '',
  email: '',
  phone: '',
  password: '',
  confirmPassword: ''
})

const error = ref('')
const loading = ref(false)

const handleRegister = async () => {
  error.value = ''

  if (form.value.password !== form.value.confirmPassword) {
    error.value = '两次输入的密码不一致'
    return
  }

  loading.value = true

  try {
    const userData = {
      username: form.value.username,
      email: form.value.email,
      password: form.value.password
    }

    if (form.value.phone) {
      userData.phone = form.value.phone
    }

    await userStore.register(userData)
    router.push('/')
  } catch (e) {
    error.value = e.message || '注册失败'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.navbar {
  margin-bottom: 50px;
}
</style>
