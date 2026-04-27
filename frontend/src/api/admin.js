import request from '@/utils/request'

export function getDashboard() {
  return request.get('/admin/dashboard')
}

export function getUsers(params) {
  return request.get('/admin/users', { params })
}

export function updateUserStatus(id, status) {
  return request.put(`/admin/users/${id}/status`, { status })
}

export function getShops(params) {
  return request.get('/admin/shops', { params })
}

export function updateShopStatus(id, status) {
  return request.put(`/admin/shops/${id}/status`, { status })
}

export function getCoupons(params) {
  return request.get('/admin/coupons', { params })
}

export function getReviews(params) {
  return request.get('/admin/reviews', { params })
}

export function deleteReview(id) {
  return request.delete(`/admin/reviews/${id}`)
}
