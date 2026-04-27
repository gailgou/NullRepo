import request from '@/utils/request'

export function addFavorite(shopId) {
  return request.post('/favorites', { shopId })
}

export function removeFavorite(shopId) {
  return request.delete(`/favorites/${shopId}`)
}

export function getMyFavorites(params) {
  return request.get('/favorites/my/list', { params })
}

export function checkFavorite(shopId) {
  return request.get(`/favorites/check/${shopId}`)
}
