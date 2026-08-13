import axios from 'axios'

const API_ORIGIN = import.meta.env.VITE_API_BASE || 'http://localhost:5000'

const http = axios.create({
  baseURL: API_ORIGIN,
  timeout: 30000,
})

const messageFromError = (error, fallback = '请求失败，请稍后重试') => {
  if (error?.code === 'ECONNABORTED') return '请求超时，请检查后端服务状态'
  if (!error?.response) return '无法连接后端服务，请确认服务已启动'
  return error.response?.data?.message || fallback
}

export const api = {
  origin: API_ORIGIN,
  messageFromError,

  health() {
    return http.get('/')
  },

  collections() {
    return http.get('/api/collections')
  },

  collectionSummary() {
    return http.get('/api/collections/summary')
  },

  documents() {
    return http.get('/api/documents')
  },

  collectionInfo(name) {
    return http.get(`/api/collection/${encodeURIComponent(name)}/info`)
  },

  query(payload) {
    return http.post('/api/query', payload, { timeout: 120000 })
  },

  search(payload) {
    return http.post('/api/search', payload)
  },

  upload(formData, onUploadProgress) {
    return http.post('/api/upload_file', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 120000,
      onUploadProgress,
    })
  },

  clearCollection(name) {
    return http.post(`/api/collection/${encodeURIComponent(name)}/clear`)
  },

  deleteCollection(name) {
    return http.delete(`/api/collection/${encodeURIComponent(name)}`)
  },
}

