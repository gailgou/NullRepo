import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json'
  }
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      if (window.location.pathname !== '/login' && window.location.pathname !== '/register') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export const authApi = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  logout: () => api.post('/auth/logout'),
  getCurrentUser: () => api.get('/auth/me'),
  updateProfile: (data) => api.put('/auth/profile', data),
  changePassword: (data) => api.put('/auth/password', data),
  checkAuth: () => api.get('/auth/check')
};

export const ledgerApi = {
  getLedgers: (params) => api.get('/ledgers', { params }),
  getLedger: (ledgerId) => api.get(`/ledgers/${ledgerId}`),
  createLedger: (data) => api.post('/ledgers', data),
  updateLedger: (ledgerId, data) => api.put(`/ledgers/${ledgerId}`, data),
  deleteLedger: (ledgerId) => api.delete(`/ledgers/${ledgerId}`),
  setDefault: (ledgerId) => api.post(`/ledgers/${ledgerId}/default`),
  getStats: (ledgerId, params) => api.get(`/ledgers/${ledgerId}/stats`, { params })
};

export const categoryApi = {
  getCategories: (ledgerId, params) => 
    api.get(`/ledgers/${ledgerId}/categories`, { params }),
  getCategory: (ledgerId, categoryId) => 
    api.get(`/ledgers/${ledgerId}/categories/${categoryId}`),
  createCategory: (ledgerId, data) => 
    api.post(`/ledgers/${ledgerId}/categories`, data),
  updateCategory: (ledgerId, categoryId, data) => 
    api.put(`/ledgers/${ledgerId}/categories/${categoryId}`, data),
  deleteCategory: (ledgerId, categoryId) => 
    api.delete(`/ledgers/${ledgerId}/categories/${categoryId}`),
  batchSort: (ledgerId, data) => 
    api.post(`/ledgers/${ledgerId}/categories/batch-sort`, data)
};

export const transactionApi = {
  getTransactions: (ledgerId, params) => 
    api.get(`/ledgers/${ledgerId}/transactions`, { params }),
  getTransaction: (ledgerId, transactionId) => 
    api.get(`/ledgers/${ledgerId}/transactions/${transactionId}`),
  createTransaction: (ledgerId, data) => 
    api.post(`/ledgers/${ledgerId}/transactions`, data),
  updateTransaction: (ledgerId, transactionId, data) => 
    api.put(`/ledgers/${ledgerId}/transactions/${transactionId}`, data),
  deleteTransaction: (ledgerId, transactionId) => 
    api.delete(`/ledgers/${ledgerId}/transactions/${transactionId}`),
  getDailySummary: (ledgerId, params) => 
    api.get(`/ledgers/${ledgerId}/transactions/daily-summary`, { params }),
  getCategorySummary: (ledgerId, params) => 
    api.get(`/ledgers/${ledgerId}/transactions/category-summary`, { params })
};

export const collaborationApi = {
  getInvitations: (params) => 
    api.get('/invitations', { params }),
  getInvitation: (token) => 
    api.get(`/invitations/${token}`),
  acceptInvitation: (data) => 
    api.post('/invitations/accept', data),
  getCollaborations: (ledgerId, params) => 
    api.get(`/${ledgerId}/collaborations`, { params }),
  createInvitation: (ledgerId, data) => 
    api.post(`/${ledgerId}/invitations`, data),
  declineInvitation: (collaborationId) => 
    api.post(`/${collaborationId}/decline`),
  revokeCollaboration: (collaborationId) => 
    api.post(`/${collaborationId}/revoke`),
  updatePermission: (collaborationId, data) => 
    api.put(`/${collaborationId}/permission`, data)
};

export default api;
