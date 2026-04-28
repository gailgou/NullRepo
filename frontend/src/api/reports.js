import api from './index'

export function createReport(data) {
  return api.post('/reports', data)
}

export function getMyReports(params = {}) {
  return api.get('/reports/my', { params })
}
