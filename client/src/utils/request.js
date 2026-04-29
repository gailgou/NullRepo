import axios from 'axios'
import { ElMessage } from 'element-plus'

const request = axios.create({
  baseURL: '/api',
  timeout: 10000
})

request.interceptors.request.use(
  config => {
    console.log('[Request]', config.method.toUpperCase(), config.url)
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => {
    console.error('[Request Error]', error)
    return Promise.reject(error)
  }
)

request.interceptors.response.use(
  response => {
    console.log('[Response]', response.config.url, response.status)
    return response.data
  },
  error => {
    console.error('[Response Error]', error)
    
    if (error.response) {
      console.error('[Error Status]', error.response.status)
      console.error('[Error Data]', error.response.data)
      
      switch (error.response.status) {
        case 401:
          ElMessage.error('登录已过期，请重新登录')
          localStorage.removeItem('token')
          localStorage.removeItem('user')
          localStorage.removeItem('organization')
          window.location.href = '/login'
          break
        case 403:
          ElMessage.error(error.response.data?.message || '无权访问')
          break
        case 404:
          ElMessage.error('请求的资源不存在')
          break
        case 400:
          ElMessage.error(error.response.data?.message || '请求参数错误')
          break
        case 500:
          ElMessage.error('服务器错误，请稍后重试')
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

export default request
