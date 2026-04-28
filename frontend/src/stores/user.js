import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as authApi from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const anonymousId = ref(localStorage.getItem('anonymousId') || '')
  const isAdmin = ref(localStorage.getItem('isAdmin') === 'true')
  const categories = ref([])

  const isLoggedIn = computed(() => !!anonymousId.value)

  async function initUser() {
    try {
      if (!anonymousId.value) {
        await login()
      }
      await getCategories()
    } catch (error) {
      console.warn('用户初始化失败:', error)
    }
  }

  async function login() {
    try {
      const res = await authApi.login()
      anonymousId.value = res.data.anonymous_id
      isAdmin.value = res.data.is_admin || false
      localStorage.setItem('anonymousId', anonymousId.value)
      localStorage.setItem('isAdmin', isAdmin.value.toString())
      return res
    } catch (error) {
      console.error('登录失败:', error)
      anonymousId.value = 'guest_' + Date.now()
      localStorage.setItem('anonymousId', anonymousId.value)
      throw error
    }
  }

  async function adminLogin(username, password) {
    try {
      const res = await authApi.adminLogin(username, password)
      anonymousId.value = res.data.anonymous_id
      isAdmin.value = res.data.is_admin
      localStorage.setItem('anonymousId', anonymousId.value)
      localStorage.setItem('isAdmin', isAdmin.value.toString())
      return res
    } catch (error) {
      console.error('管理员登录失败:', error)
      throw error
    }
  }

  async function getCategories() {
    try {
      const res = await authApi.getCategories()
      categories.value = res.data.categories
      return res
    } catch (error) {
      console.error('获取分类失败:', error)
    }
  }

  function logout() {
    anonymousId.value = ''
    isAdmin.value = false
    localStorage.removeItem('anonymousId')
    localStorage.removeItem('isAdmin')
  }

  return {
    anonymousId,
    isAdmin,
    categories,
    isLoggedIn,
    initUser,
    login,
    adminLogin,
    getCategories,
    logout
  }
})
