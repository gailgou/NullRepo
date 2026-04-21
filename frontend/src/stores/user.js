import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))

  const isAuthenticated = computed(() => !!token.value)
  const isTeacher = computed(() => user.value?.role === 'teacher')
  const isStudent = computed(() => user.value?.role === 'student')

  async function login(username, password) {
    const response = await authApi.login({ username, password })
    const { token: newToken, user: userData } = response.data
    
    token.value = newToken
    user.value = userData
    
    localStorage.setItem('token', newToken)
    localStorage.setItem('user', JSON.stringify(userData))
    
    return response
  }

  async function register(userData) {
    const response = await authApi.register(userData)
    return response
  }

  async function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  async function updateProfile(data) {
    const response = await authApi.updateProfile(data)
    if (response.data.user) {
      user.value = response.data.user
      localStorage.setItem('user', JSON.stringify(response.data.user))
    }
    return response
  }

  function restoreAuth() {
    const savedToken = localStorage.getItem('token')
    const savedUser = localStorage.getItem('user')
    
    if (savedToken && savedUser) {
      token.value = savedToken
      user.value = JSON.parse(savedUser)
    }
  }

  return {
    token,
    user,
    isAuthenticated,
    isTeacher,
    isStudent,
    login,
    register,
    logout,
    updateProfile,
    restoreAuth
  }
})
