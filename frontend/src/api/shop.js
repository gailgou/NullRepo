import request from '@/utils/request'

export function getAllShops(params) {
  return request.get('/shops', { params })
}

export function getShopById(id) {
  return request.get(`/shops/${id}`)
}

export function searchShops(params) {
  return request.get('/shops/search', { params })
}

export function createShop(data) {
  return request.post('/shops', data)
}

export function getMyShop() {
  return request.get('/shops/my/shop')
}

export function updateShop(data) {
  return request.put('/shops/my/shop', data)
}

export function getShopReviews(shopId, params) {
  return request.get(`/shops/${shopId}/reviews`, { params })
}

export function getShopCoupons(shopId) {
  return request.get(`/shops/${shopId}/coupons`)
}
