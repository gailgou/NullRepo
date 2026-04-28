import api from './index'

export function createComment(data) {
  return api.post('/comments', data)
}

export function deleteComment(id) {
  return api.delete(`/comments/${id}`)
}

export function getPostComments(postId) {
  return api.get(`/comments/post/${postId}`)
}
