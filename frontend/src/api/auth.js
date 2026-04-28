import api from './index'

export function login() {
  return api.post('/auth/login')
}

export function adminLogin(username, password) {
  return api.post('/auth/admin/login', { username, password })
}

export function getMe() {
  return api.get('/auth/me')
}

export function getCategories() {
  return api.get('/auth/categories')
}
