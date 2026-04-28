import api from './index'

export function getDashboard() {
  return api.get('/admin/dashboard')
}

export function getPendingPosts(params = {}) {
  return api.get('/admin/posts/pending', { params })
}

export function reviewPost(data) {
  return api.post('/admin/posts/review', data)
}

export function getReports(params = {}) {
  return api.get('/admin/reports', { params })
}

export function handleReport(id, data) {
  return api.post(`/admin/reports/${id}/handle`, data)
}

export function getAllPosts(params = {}) {
  return api.get('/admin/posts/all', { params })
}

export function removePost(id, data) {
  return api.post(`/admin/posts/${id}/remove`, data)
}

export function restorePost(id) {
  return api.post(`/admin/posts/${id}/restore`)
}
