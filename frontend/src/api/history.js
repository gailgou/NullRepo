import request from '@/utils/request'

export function getMyHistory(params) {
  return request.get('/history/my/list', { params })
}

export function clearHistory() {
  return request.delete('/history/clear')
}
