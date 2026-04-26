import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { userApi } from '@/api'

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || '')

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.role === 'admin')
  const isApprover = computed(() => user.value?.role === 'approver' || user.value?.role === 'admin')
  const isEmployee = computed(() => user.value?.role === 'employee')

  const roleLabel = computed(() => {
    const roleMap = {
      employee: '员工',
      admin: '管理员',
      approver: '审批人'
    }
    return roleMap[user.value?.role] || user.value?.role
  })

  async function login(username, password) {
    const res = await userApi.login({ username, password })
    token.value = res.token
    user.value = res.user
    localStorage.setItem('token', res.token)
    return res
  }

  async function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
  }

  async function getProfile(ignoreError = false) {
    const res = await userApi.getProfile(ignoreError)
    user.value = res.user
    return res
  }

  async function updateProfile(data) {
    const res = await userApi.updateProfile(data)
    user.value = res.user
    return res
  }

  async function changePassword(oldPassword, newPassword) {
    return await userApi.changePassword({ oldPassword, newPassword })
  }

  return {
    user,
    token,
    isLoggedIn,
    isAdmin,
    isApprover,
    isEmployee,
    roleLabel,
    login,
    logout,
    getProfile,
    updateProfile,
    changePassword
  }
})
