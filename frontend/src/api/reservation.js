import request from '@/utils/request'

export function createReservation(data) {
  return request.post('/reservations', data)
}

export function getMyReservations(params) {
  return request.get('/reservations/my/list', { params })
}

export function getReservationById(id) {
  return request.get(`/reservations/${id}`)
}

export function cancelReservation(id) {
  return request.put(`/reservations/${id}/cancel`)
}

export function getShopReservations(params) {
  return request.get('/reservations/shop/list', { params })
}

export function confirmReservation(id) {
  return request.put(`/reservations/${id}/confirm`)
}

export function completeReservation(id) {
  return request.put(`/reservations/${id}/complete`)
}
