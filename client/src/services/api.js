import axios from 'axios';
import useAuthStore from '../store/authStore';

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
});

api.interceptors.request.use(
  (config) => {
    const { token } = useAuthStore.getState();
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
  (response) => {
    return response;
  },
  (error) => {
    if (error.response && error.response.status === 401) {
      useAuthStore.getState().logout();
      if (window.location.pathname !== '/login' && window.location.pathname !== '/register') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export const uploadApi = {
  uploadImage: (file, onProgress) => {
    const formData = new FormData();
    formData.append('image', file);
    
    return api.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      },
      onUploadProgress: (progressEvent) => {
        if (onProgress) {
          const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          onProgress(percentCompleted);
        }
      }
    });
  },
  
  uploadMultipleImages: (files, onProgress) => {
    const formData = new FormData();
    files.forEach((file) => {
      formData.append('images', file);
    });
    
    return api.post('/upload/multiple', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      },
      onUploadProgress: (progressEvent) => {
        if (onProgress) {
          const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          onProgress(percentCompleted);
        }
      }
    });
  }
};

export const authApi = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  getProfile: () => api.get('/auth/profile'),
  updateProfile: (data) => api.put('/auth/profile', data)
};

export const petApi = {
  getPets: () => api.get('/pets'),
  getPet: (id) => api.get(`/pets/${id}`),
  createPet: (data) => api.post('/pets', data),
  updatePet: (id, data) => api.put(`/pets/${id}`, data),
  deletePet: (id) => api.delete(`/pets/${id}`)
};

export const dailyRecordApi = {
  getRecords: (params) => api.get('/daily-records', { params }),
  createRecord: (data) => api.post('/daily-records', data),
  updateRecord: (id, data) => api.put(`/daily-records/${id}`, data),
  deleteRecord: (id) => api.delete(`/daily-records/${id}`)
};

export const reminderApi = {
  getReminders: (params) => api.get('/reminders', { params }),
  getReminder: (id) => api.get(`/reminders/${id}`),
  createReminder: (data) => api.post('/reminders', data),
  updateReminder: (id, data) => api.put(`/reminders/${id}`, data),
  deleteReminder: (id) => api.delete(`/reminders/${id}`)
};

export const medicalRecordApi = {
  getRecords: (params) => api.get('/medical-records', { params }),
  getRecord: (id) => api.get(`/medical-records/${id}`),
  createRecord: (data) => api.post('/medical-records', data),
  updateRecord: (id, data) => api.put(`/medical-records/${id}`, data),
  deleteRecord: (id) => api.delete(`/medical-records/${id}`)
};

export const postApi = {
  getPosts: (params) => api.get('/posts', { params }),
  getMyPosts: (params) => api.get('/posts/my', { params }),
  getPost: (id) => api.get(`/posts/${id}`),
  createPost: (data) => api.post('/posts', data),
  likePost: (id) => api.post(`/posts/${id}/like`),
  commentPost: (id, data) => api.post(`/posts/${id}/comment`, data),
  deletePost: (id) => api.delete(`/posts/${id}`)
};

export default api;