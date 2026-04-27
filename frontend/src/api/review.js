import request from '@/utils/request'

export function createReview(data) {
  return request.post('/reviews', data)
}

export function getMyReviews(params) {
  return request.get('/reviews/my/list', { params })
}

export function getReviewById(id) {
  return request.get(`/reviews/${id}`)
}

export function updateReview(id, data) {
  return request.put(`/reviews/${id}`, data)
}

export function replyReview(id, reply) {
  return request.put(`/reviews/${id}/reply`, { reply })
}

export function getShopReviews(params) {
  return request.get('/reviews/shop/list', { params })
}
