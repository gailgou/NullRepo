<template>
  <div class="profile">
    <nav class="navbar">
      <div class="container d-flex justify-content-between align-items-center">
        <router-link to="/" class="navbar-brand">本地商户引流平台</router-link>
        <div class="d-flex align-items-center">
          <router-link to="/" class="btn btn-secondary mr-10">首页</router-link>
          <router-link to="/profile" class="btn btn-secondary mr-10">个人中心</router-link>
          <router-link to="/favorites" class="btn btn-secondary mr-10">收藏</router-link>
          <template v-if="userStore.user.role === 'merchant'">
            <router-link to="/merchant" class="btn mr-10">商户中心</router-link>
          </template>
          <button @click="handleLogout" class="btn btn-danger">退出</button>
        </div>
      </div>
    </nav>

    <div class="container">
      <div class="card">
        <h2 class="text-center mb-20">个人中心</h2>
        
        <div class="row">
          <div class="col col-6">
            <div class="card">
              <h3 class="card-header">基本信息</h3>
              <form @submit.prevent="handleUpdateProfile">
                <div class="form-group">
                  <label for="username">用户名</label>
                  <input
                    id="username"
                    v-model="form.username"
                    type="text"
                  />
                </div>

                <div class="form-group">
                  <label for="email">邮箱</label>
                  <input
                    id="email"
                    v-model="form.email"
                    type="email"
                    disabled
                  />
                </div>

                <div class="form-group">
                  <label for="phone">手机号</label>
                  <input
                    id="phone"
                    v-model="form.phone"
                    type="tel"
                    placeholder="请输入手机号"
                  />
                </div>

                <div v-if="profileError" class="error mb-10">{{ profileError }}</div>
                <div v-if="profileSuccess" class="success mb-10">{{ profileSuccess }}</div>

                <div class="form-group">
                  <button type="submit" class="btn" :disabled="profileLoading">
                    {{ profileLoading ? '更新中...' : '更新信息' }}
                  </button>
                </div>
              </form>
            </div>
          </div>

          <div class="col col-6">
            <div class="card">
              <h3 class="card-header">修改密码</h3>
              <form @submit.prevent="handleChangePassword">
                <div class="form-group">
                  <label for="oldPassword">旧密码</label>
                  <input
                    id="oldPassword"
                    v-model="passwordForm.oldPassword"
                    type="password"
                    placeholder="请输入旧密码"
                  />
                </div>

                <div class="form-group">
                  <label for="newPassword">新密码</label>
                  <input
                    id="newPassword"
                    v-model="passwordForm.newPassword"
                    type="password"
                    placeholder="请输入新密码"
                  />
                </div>

                <div class="form-group">
                  <label for="confirmNewPassword">确认新密码</label>
                  <input
                    id="confirmNewPassword"
                    v-model="passwordForm.confirmNewPassword"
                    type="password"
                    placeholder="请再次输入新密码"
                  />
                </div>

                <div v-if="passwordError" class="error mb-10">{{ passwordError }}</div>
                <div v-if="passwordSuccess" class="success mb-10">{{ passwordSuccess }}</div>

                <div class="form-group">
                  <button type="submit" class="btn" :disabled="passwordLoading">
                    {{ passwordLoading ? '修改中...' : '修改密码' }}
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>

        <div class="card mt-20">
          <h3 class="card-header">账户信息</h3>
          <div class="row">
            <div class="col col-6">
              <p><strong>用户角色：</strong>{{ userStore.user.role }}</p>
              <p><strong>账户状态：</strong>{{ userStore.user.status }}</p>
            </div>
            <div class="col col-6">
              <p><strong>注册时间：</strong>{{ userStore.user.created_at }}</p>
              <p><strong>用户ID：</strong>{{ userStore.user.id }}</p>
            </div>
          </div>
        </div>

        <div class="card mt-20">
          <h3 class="card-header">快捷入口</h3>
          <div class="d-flex">
            <router-link to="/my-coupons" class="btn btn-secondary mr-10">我的优惠券</router-link>
            <router-link to="/reservations" class="btn btn-secondary mr-10">我的预约</router-link>
            <router-link to="/favorites" class="btn btn-secondary mr-10">我的收藏</router-link>
            <router-link to="/history" class="btn btn-secondary mr-10">浏览记录</router-link>
            <template v-if="userStore.user.role !== 'merchant'">
              <router-link to="/merchant/apply" class="btn mr-10">申请成为商户</router-link>
            </template>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

const form = ref({
  username: '',
  email: '',
  phone: ''
})

const passwordForm = ref({
  oldPassword: '',
  newPassword: '',
  confirmNewPassword: ''
})

const profileError = ref('')
const profileSuccess = ref('')
const profileLoading = ref(false)

const passwordError = ref('')
const passwordSuccess = ref('')
const passwordLoading = ref(false)

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

const handleUpdateProfile = async () => {
  profileError.value = ''
  profileSuccess.value = ''
  profileLoading.value = true

  try {
    const data = {}
    if (form.value.username) data.username = form.value.username
    if (form.value.phone) data.phone = form.value.phone

    await userStore.updateProfile(data)
    profileSuccess.value = '信息更新成功'
  } catch (e) {
    profileError.value = e.message || '更新失败'
  } finally {
    profileLoading.value = false
  }
}

const handleChangePassword = async () => {
  passwordError.value = ''
  passwordSuccess.value = ''

  if (passwordForm.value.newPassword !== passwordForm.value.confirmNewPassword) {
    passwordError.value = '两次输入的新密码不一致'
    return
  }

  passwordLoading.value = true

  try {
    await userStore.changePassword(passwordForm.value.oldPassword, passwordForm.value.newPassword)
    passwordSuccess.value = '密码修改成功'
    passwordForm.value = {
      oldPassword: '',
      newPassword: '',
      confirmNewPassword: ''
    }
  } catch (e) {
    passwordError.value = e.message || '修改失败'
  } finally {
    passwordLoading.value = false
  }
}

onMounted(() => {
  form.value.username = userStore.user.username || ''
  form.value.email = userStore.user.email || ''
  form.value.phone = userStore.user.phone || ''
})
</script>

<style scoped>
.navbar {
  margin-bottom: 30px;
}

.mt-20 {
  margin-top: 20px;
}
</style>
