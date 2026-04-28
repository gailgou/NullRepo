import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

api.interceptors.request.use(
  (config) => {
    const anonymousId = localStorage.getItem('anonymousId')
    if (anonymousId) {
      config.headers['X-Anonymous-Id'] = anonymousId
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
    const message = error.response?.data?.error || error.message || '请求失败'
    
    if (error.response?.status === 401) {
      localStorage.removeItem('anonymousId')
      localStorage.removeItem('isAdmin')
      router.push('/home')
    } else if (error.response?.status === 403) {
      ElMessage.warning(message)
    } else {
      ElMessage.error(message)
    }
    
    return Promise.reject(error)
  }
)

export default api
