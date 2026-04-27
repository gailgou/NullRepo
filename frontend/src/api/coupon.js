import request from '@/utils/request'

export function getAvailableCoupons(params) {
  return request.get('/coupons/available', { params })
}

export function getCouponById(id) {
  return request.get(`/coupons/${id}`)
}

export function claimCoupon(id) {
  return request.post(`/coupons/${id}/claim`)
}

export function getMyCoupons(params) {
  return request.get('/coupons/my/list', { params })
}

export function useCoupon(id) {
  return request.post(`/coupons/my/${id}/use`)
}

export function verifyCoupon(couponCode) {
  return request.post('/coupons/verify', { couponCode })
}

export function createCoupon(data) {
  return request.post('/coupons', data)
}

export function getMerchantCoupons(params) {
  return request.get('/coupons/my/merchant', { params })
}

export function updateCoupon(id, data) {
  return request.put(`/coupons/${id}`, data)
}

export function deleteCoupon(id) {
  return request.delete(`/coupons/${id}`)
}
