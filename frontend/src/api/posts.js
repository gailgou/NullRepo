import api from './index'

export function getPosts(params = {}) {
  return api.get('/posts', { params })
}

export function getPost(id) {
  return api.get(`/posts/${id}`)
}

export function createPost(data) {
  return api.post('/posts', data)
}

export function updatePost(id, data) {
  return api.put(`/posts/${id}`, data)
}

export function deletePost(id) {
  return api.delete(`/posts/${id}`)
}

export function toggleFavorite(id) {
  return api.post(`/posts/${id}/favorite`)
}
