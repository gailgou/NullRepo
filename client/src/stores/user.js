import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import request from '@/utils/request'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
  const organization = ref(JSON.parse(localStorage.getItem('organization') || 'null'))

  const isLoggedIn = computed(() => !!token.value)
  const role = computed(() => user.value?.role || '')
  const isAdmin = computed(() => role.value === 'admin')
  const isVolunteer = computed(() => role.value === 'volunteer')
  const isOrganization = computed(() => role.value === 'organization')

  const login = async (loginData) => {
    const response = await request.post('/users/login', loginData)
    token.value = response.token
    user.value = response.user
    organization.value = response.organization
    
    localStorage.setItem('token', response.token)
    localStorage.setItem('user', JSON.stringify(response.user))
    if (response.organization) {
      localStorage.setItem('organization', JSON.stringify(response.organization))
    }
    
    return response
  }

  const register = async (registerData) => {
    const response = await request.post('/users/register', registerData)
    return response
  }

  const logout = () => {
    token.value = ''
    user.value = null
    organization.value = null
    
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    localStorage.removeItem('organization')
  }

  const getProfile = async () => {
    const response = await request.get('/users/profile')
    user.value = response.user
    organization.value = response.organization
    
    localStorage.setItem('user', JSON.stringify(response.user))
    if (response.organization) {
      localStorage.setItem('organization', JSON.stringify(response.organization))
    }
    
    return response
  }

  const updateProfile = async (profileData) => {
    const response = await request.put('/users/profile', profileData)
    user.value = response.user
    localStorage.setItem('user', JSON.stringify(response.user))
    return response
  }

  return {
    token,
    user,
    organization,
    isLoggedIn,
    role,
    isAdmin,
    isVolunteer,
    isOrganization,
    login,
    register,
    logout,
    getProfile,
    updateProfile
  }
})
