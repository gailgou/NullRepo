import axios from 'axios';

const apiBaseUrl = (window as any).apiBaseUrl || 'http://localhost:3001';

const api = axios.create({
  baseURL: apiBaseUrl,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
});

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  register: (data: { username: string; email: string; password: string }) =>
    api.post('/api/users/register', data),
  login: (data: { email: string; password: string }) =>
    api.post('/api/users/login', data),
  getProfile: () => api.get('/api/users/profile'),
  updateProfile: (data: { username?: string; avatar?: string; bio?: string }) =>
    api.put('/api/users/profile', data),
  bindHobby: (hobbyId: number) =>
    api.post('/api/users/bind-hobby', { hobbyId }),
  unbindHobby: (hobbyId: number) =>
    api.delete(`/api/users/unbind-hobby/${hobbyId}`)
};

export const hobbyAPI = {
  getAll: () => api.get('/api/hobbies'),
  getById: (id: number) => api.get(`/api/hobbies/${id}`),
  create: (data: { name: string; description?: string; icon?: string; color?: string }) =>
    api.post('/api/hobbies', data),
  getGroups: (hobbyId: number) => api.get(`/api/hobbies/${hobbyId}/groups`),
  getPosts: (hobbyId: number, params?: { page?: number; limit?: number }) =>
    api.get(`/api/hobbies/${hobbyId}/posts`, { params })
};

export const groupAPI = {
  getAll: () => api.get('/api/groups'),
  getById: (id: number) => api.get(`/api/groups/${id}`),
  create: (data: { name: string; description?: string; hobbyId: number; maxMembers?: number }) =>
    api.post('/api/groups', data),
  join: (groupId: number) => api.post(`/api/groups/${groupId}/join`),
  leave: (groupId: number) => api.post(`/api/groups/${groupId}/leave`)
};

export const postAPI = {
  getAll: (params?: { page?: number; limit?: number; hobbyId?: number; groupId?: number }) =>
    api.get('/api/posts', { params }),
  getById: (id: number) => api.get(`/api/posts/${id}`),
  create: (data: { title: string; content: string; hobbyId?: number; groupId?: number; images?: string }) =>
    api.post('/api/posts', data),
  update: (id: number, data: { title?: string; content?: string; images?: string }) =>
    api.put(`/api/posts/${id}`, data),
  delete: (id: number) => api.delete(`/api/posts/${id}`),
  like: (id: number) => api.post(`/api/posts/${id}/like`),
  unlike: (id: number) => api.post(`/api/posts/${id}/unlike`),
  comment: (id: number, data: { content: string; parentId?: number }) =>
    api.post(`/api/posts/${id}/comment`, data)
};

export const topicAPI = {
  getAll: (params?: { page?: number; limit?: number; hobbyId?: number; groupId?: number }) =>
    api.get('/api/topics', { params }),
  getById: (id: number) => api.get(`/api/topics/${id}`),
  create: (data: { title: string; content: string; hobbyId?: number; groupId?: number }) =>
    api.post('/api/topics', data),
  reply: (id: number, data: { content: string; parentId?: number }) =>
    api.post(`/api/topics/${id}/reply`, data)
};

export const eventAPI = {
  getAll: (params?: { page?: number; limit?: number; hobbyId?: number; groupId?: number }) =>
    api.get('/api/events', { params }),
  getById: (id: number) => api.get(`/api/events/${id}`),
  create: (data: {
    title: string;
    description: string;
    hobbyId?: number;
    groupId?: number;
    location: string;
    eventDate: string;
    maxParticipants?: number;
  }) => api.post('/api/events', data),
  register: (id: number) => api.post(`/api/events/${id}/register`),
  cancel: (id: number) => api.post(`/api/events/${id}/cancel`)
};

export default api;
