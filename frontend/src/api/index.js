import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api',
  timeout: 300000  // 300 秒超时（方案生成需要较长时间）
})

api.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

api.interceptors.response.use(
  response => {
    return response
  },
  error => {
    if (error.response) {
      const { status, data } = error.response

      if (status === 401) {
        ElMessage.error('登录已过期，请重新登录')
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        window.location.href = '/login'
      } else if (status === 403) {
        ElMessage.error('权限不足')
      } else {
        ElMessage.error(data.detail || data.message || '请求失败')
      }
    } else if (error.request) {
      // 请求已发出但没有收到响应
      console.error('网络错误详情:', error.message)
      ElMessage.error('网络错误，请检查后端是否正常运行')
    } else {
      ElMessage.error('请求配置错误：' + error.message)
    }

    return Promise.reject(error)
  }
)

export default api
