<template>
  <div class="login">
    <nav class="navbar">
      <div class="container">
        <router-link to="/" class="navbar-brand">本地商户引流平台</router-link>
      </div>
    </nav>

    <div class="container">
      <div class="row">
        <div class="col" style="max-width: 650px; margin: 0 auto;">
          <div class="card" style="padding: 40px;">
            <h2 class="text-center mb-30" style="font-size: 24px;">用户登录</h2>
            <form @submit.prevent="handleLogin">
              <div class="form-group" style="margin-bottom: 25px;">
                <label for="email" style="font-size: 15px; margin-bottom: 10px;">邮箱</label>
                <input
                  id="email"
                  v-model="form.email"
                  type="email"
                  placeholder="请输入邮箱"
                  style="padding: 15px; font-size: 15px; border-radius: 8px;"
                  required
                />
              </div>

              <div class="form-group" style="margin-bottom: 25px;">
                <label for="password" style="font-size: 15px; margin-bottom: 10px;">密码</label>
                <input
                  id="password"
                  v-model="form.password"
                  type="password"
                  placeholder="请输入密码"
                  style="padding: 15px; font-size: 15px; border-radius: 8px;"
                  required
                />
              </div>

              <div v-if="error" class="error mb-15" style="padding: 12px; background-color: #fdf2f2; border-radius: 6px; color: #dc2626;">{{ error }}</div>

              <div class="form-group text-center" style="margin-top: 30px;">
                <button type="submit" class="btn" :disabled="loading" style="padding: 15px 40px; font-size: 16px; border-radius: 8px; min-width: 150px;">
                  {{ loading ? '登录中...' : '登录' }}
                </button>
              </div>

              <div class="text-center">
                还没有账号？<router-link to="/register">立即注册</router-link>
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
  email: '',
  password: ''
})

const error = ref('')
const loading = ref(false)

const handleLogin = async () => {
  error.value = ''
  loading.value = true

  try {
    await userStore.login(form.value.email, form.value.password)
    router.push('/')
  } catch (e) {
    error.value = e.message || '登录失败'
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
