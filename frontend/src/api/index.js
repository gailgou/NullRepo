import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000
})

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

api.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    const message = error.response?.data?.message || '请求失败'
    const url = error.config?.url || ''
    const method = error.config?.method || ''
    const ignoreError = error.config?._ignoreError || false
    
    const isLoginRequest = url.includes('/users/login') && method === 'post'
    const isRegisterRequest = url.includes('/users/register') && method === 'post'
    
    if (ignoreError) {
      return Promise.reject(error)
    }
    
    if (error.response?.status === 401) {
      if (isLoginRequest) {
        ElMessage.error(message)
      } else {
        localStorage.removeItem('token')
        router.push('/login')
        ElMessage.error('登录已过期，请重新登录')
      }
    } else if (error.response?.status === 403) {
      ElMessage.error('权限不足')
    } else if (error.response?.status === 503) {
      ElMessage.error('服务暂不可用，请稍后重试')
    } else {
      ElMessage.error(message)
    }
    
    return Promise.reject(error)
  }
)

export const userApi = {
  login: (data) => api.post('/users/login', data),
  register: (data) => api.post('/users/register', data),
  getProfile: (ignoreError = false) => api.get('/users/profile', {
    ...(ignoreError ? { _ignoreError: true } : {})
  }),
  updateProfile: (data) => api.put('/users/profile', data),
  changePassword: (data) => api.put('/users/password', data),
  getAll: (params) => api.get('/users', { params }),
  updateStatus: (id, status) => api.put(`/users/${id}/status`, { status })
}

export const attendanceApi = {
  clockIn: (data) => api.post('/attendance/clock-in', data),
  clockOut: (data) => api.post('/attendance/clock-out', data),
  getToday: () => api.get('/attendance/today'),
  getHistory: (params) => api.get('/attendance/history', { params }),
  getAll: (params) => api.get('/attendance', { params })
}

export const locationApi = {
  getAll: (params) => api.get('/locations', { params }),
  getById: (id) => api.get(`/locations/${id}`),
  create: (data) => api.post('/locations', data),
  update: (id, data) => api.put(`/locations/${id}`, data),
  delete: (id) => api.delete(`/locations/${id}`)
}

export const ruleApi = {
  getDefault: () => api.get('/rules/default'),
  getAll: (params) => api.get('/rules', { params }),
  getById: (id) => api.get(`/rules/${id}`),
  create: (data) => api.post('/rules', data),
  update: (id, data) => api.put(`/rules/${id}`, data),
  delete: (id) => api.delete(`/rules/${id}`)
}

export const statisticsApi = {
  getDaily: (params) => api.get('/statistics/daily', { params }),
  getMonthly: (params) => api.get('/statistics/monthly', { params }),
  getPersonal: (params) => api.get('/statistics/personal', { params })
}

export const makeUpCardApi = {
  create: (data) => {
    const formData = new FormData()
    Object.keys(data).forEach(key => {
      if (key === 'evidence' && data[key]) {
        data[key].forEach(file => formData.append('evidence', file))
      } else if (data[key] !== undefined && data[key] !== null) {
        formData.append(key, data[key])
      }
    })
    return api.post('/makeupcards', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  getMy: (params) => api.get('/makeupcards/my', { params }),
  getPending: (params) => api.get('/makeupcards/pending', { params }),
  getAll: (params) => api.get('/makeupcards', { params }),
  getById: (id) => api.get(`/makeupcards/${id}`),
  approve: (id, data) => api.put(`/makeupcards/${id}/approve`, data),
  reject: (id, data) => api.put(`/makeupcards/${id}/reject`, data)
}

export default api
