import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const request = axios.create({
  baseURL: '/api',
  timeout: 10000
})

request.interceptors.request.use(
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

request.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    if (error.response) {
      switch (error.response.status) {
        case 401:
          ElMessage.error('登录已过期，请重新登录')
          localStorage.removeItem('token')
          localStorage.removeItem('user')
          router.push('/login')
          break
        case 403:
          ElMessage.error('没有权限访问此资源')
          break
        case 404:
          ElMessage.error('请求的资源不存在')
          break
        case 500:
          ElMessage.error('服务器内部错误')
          break
        default:
          ElMessage.error(error.response.data?.message || '请求失败')
      }
    } else {
      ElMessage.error('网络错误，请检查网络连接')
    }
    return Promise.reject(error)
  }
)

export const authApi = {
  login: (data) => request.post('/auth/login', data),
  register: (data) => request.post('/auth/register', data),
  getProfile: () => request.get('/auth/profile'),
  updateProfile: (data) => request.put('/auth/profile', data)
}

export const classApi = {
  getAll: () => request.get('/classes'),
  getById: (id) => request.get(`/classes/${id}`),
  create: (data) => request.post('/classes', data),
  update: (id, data) => request.put(`/classes/${id}`, data),
  delete: (id) => request.delete(`/classes/${id}`)
}

export const studentApi = {
  getAll: () => request.get('/students'),
  getById: (id) => request.get(`/students/${id}`),
  create: (data) => request.post('/students', data),
  update: (id, data) => request.put(`/students/${id}`, data),
  delete: (id) => request.delete(`/students/${id}`)
}

export const attendanceApi = {
  setDate: (data) => request.post('/attendance/set-date', data),
  activate: (data) => request.post('/attendance/activate', data),
  end: (data) => request.post('/attendance/end', data),
  checkIn: (data) => request.post('/attendance/check-in', data),
  checkOut: (data) => request.post('/attendance/check-out', data),
  getRecords: (params) => request.get('/attendance/records', { params })
}

export const leaveApi = {
  getAll: (params) => request.get('/leaves', { params }),
  getById: (id) => request.get(`/leaves/${id}`),
  create: (data) => request.post('/leaves', data),
  approve: (id, data) => request.put(`/leaves/${id}/approve`, data),
  reject: (id, data) => request.put(`/leaves/${id}/reject`, data)
}

export const statisticsApi = {
  getDashboard: () => request.get('/statistics/dashboard'),
  getClassStats: (classId, params) => request.get(`/statistics/class/${classId}`, { params }),
  getStudentStats: (studentId, params) => request.get(`/statistics/student/${studentId}`, { params })
}

export const logApi = {
  getAll: (params) => request.get('/logs', { params }),
  getCategories: () => request.get('/logs/categories'),
  getMyLogs: (params) => request.get('/logs/my-logs', { params })
}

export default request
