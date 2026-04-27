import request from '@/utils/request'

export function submitApplication(data) {
  return request.post('/merchant/apply', data)
}

export function getApplicationStatus() {
  return request.get('/merchant/application')
}

export function getAllApplications(params) {
  return request.get('/merchant/applications', { params })
}

export function reviewApplication(id, data) {
  return request.put(`/merchant/applications/${id}/review`, data)
}
