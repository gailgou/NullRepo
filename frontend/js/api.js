const API_BASE_URL = 'http://localhost:5001/api';
const API_TIMEOUT = 10000;

class ApiService {
    constructor() {
        this.baseURL = API_BASE_URL;
    }

    getToken() {
        return localStorage.getItem('access_token');
    }

    setToken(token) {
        localStorage.setItem('access_token', token);
    }

    clearToken() {
        localStorage.removeItem('access_token');
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const token = this.getToken();

        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };

        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }

        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), API_TIMEOUT);

        try {
            const response = await fetch(url, {
                method: options.method || 'GET',
                headers,
                body: options.body ? JSON.stringify(options.body) : undefined,
                signal: controller.signal
            });

            clearTimeout(timeoutId);

            const data = await response.json();

            if (!response.ok) {
                if (response.status === 401) {
                    this.clearToken();
                    window.dispatchEvent(new CustomEvent('auth:logout'));
                }
                throw new Error(data.error || '请求失败');
            }

            return data;
        } catch (error) {
            clearTimeout(timeoutId);
            console.error('API Error:', error);
            
            if (error.name === 'AbortError') {
                throw new Error('请求超时，请检查网络连接');
            }
            
            if (error.message.includes('Failed to fetch')) {
                throw new Error('无法连接到服务器，请稍后重试');
            }
            
            throw error;
        }
    }

    get(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    }

    post(endpoint, body) {
        return this.request(endpoint, { method: 'POST', body });
    }

    put(endpoint, body) {
        return this.request(endpoint, { method: 'PUT', body });
    }

    delete(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    }

    async login(username, password) {
        const data = await this.post('/auth/login', { username, password });
        if (data.access_token) {
            this.setToken(data.access_token);
        }
        return data;
    }

    async register(userData) {
        return this.post('/auth/register', userData);
    }

    async getProfile() {
        return this.get('/auth/profile');
    }

    async updateProfile(data) {
        return this.put('/auth/profile', data);
    }

    async bindCommunity(communityId) {
        return this.post('/auth/bind-community', { community_id: communityId });
    }

    async getCommunities() {
        return this.get('/community');
    }

    async getItems(params = {}) {
        const query = new URLSearchParams();
        Object.entries(params).forEach(([key, value]) => {
            if (value) query.append(key, value);
        });
        const queryString = query.toString();
        return this.get(`/item${queryString ? '?' + queryString : ''}`);
    }

    async getMyItems() {
        return this.get('/item/my');
    }

    async getItem(id) {
        return this.get(`/item/${id}`);
    }

    async createItem(itemData) {
        return this.post('/item', itemData);
    }

    async updateItem(id, data) {
        return this.put(`/item/${id}`, data);
    }

    async deleteItem(id) {
        return this.delete(`/item/${id}`);
    }

    async buyItem(id) {
        return this.post(`/item/${id}/buy`);
    }

    async getExchangeRequests() {
        return this.get('/item/exchange/requests');
    }

    async createExchangeRequest(toItemId, fromItemId, message) {
        return this.post(`/item/exchange/${toItemId}/request`, { from_item_id: fromItemId, message });
    }

    async approveExchangeRequest(requestId) {
        return this.post(`/item/exchange/requests/${requestId}/approve`);
    }

    async rejectExchangeRequest(requestId) {
        return this.post(`/item/exchange/requests/${requestId}/reject`);
    }

    async getHelpRequests(params = {}) {
        const query = new URLSearchParams();
        Object.entries(params).forEach(([key, value]) => {
            if (value) query.append(key, value);
        });
        const queryString = query.toString();
        return this.get(`/help${queryString ? '?' + queryString : ''}`);
    }

    async getMyHelpRequests() {
        return this.get('/help/my');
    }

    async getMyHelpResponses() {
        return this.get('/help/my-responses');
    }

    async getHelpRequest(id) {
        return this.get(`/help/${id}`);
    }

    async createHelpRequest(data) {
        return this.post('/help', data);
    }

    async updateHelpRequest(id, data) {
        return this.put(`/help/${id}`, data);
    }

    async deleteHelpRequest(id) {
        return this.delete(`/help/${id}`);
    }

    async respondToHelp(helpId, message, contactPhone) {
        return this.post(`/help/${helpId}/respond`, { message, contact_phone: contactPhone });
    }

    async acceptHelpResponse(responseId) {
        return this.post(`/help/responses/${responseId}/accept`);
    }

    async rejectHelpResponse(responseId) {
        return this.post(`/help/responses/${responseId}/reject`);
    }

    async completeHelpResponse(responseId) {
        return this.post(`/help/responses/${responseId}/complete`);
    }

    async getNotifications(params = {}) {
        const query = new URLSearchParams();
        Object.entries(params).forEach(([key, value]) => {
            if (value) query.append(key, value);
        });
        const queryString = query.toString();
        return this.get(`/notification${queryString ? '?' + queryString : ''}`);
    }

    async getNotification(id) {
        return this.get(`/notification/${id}`);
    }

    async createNotification(data) {
        return this.post('/notification', data);
    }

    async updateNotification(id, data) {
        return this.put(`/notification/${id}`, data);
    }

    async deleteNotification(id) {
        return this.delete(`/notification/${id}`);
    }

    async getActivities(params = {}) {
        const query = new URLSearchParams();
        Object.entries(params).forEach(([key, value]) => {
            if (value) query.append(key, value);
        });
        const queryString = query.toString();
        return this.get(`/activity${queryString ? '?' + queryString : ''}`);
    }

    async getAllActivities() {
        return this.get('/activity/all');
    }

    async getMyActivities() {
        return this.get('/activity/my');
    }

    async getActivity(id) {
        return this.get(`/activity/${id}`);
    }

    async createActivity(data) {
        return this.post('/activity', data);
    }

    async updateActivity(id, data) {
        return this.put(`/activity/${id}`, data);
    }

    async deleteActivity(id) {
        return this.delete(`/activity/${id}`);
    }

    async registerActivity(id, note) {
        return this.post(`/activity/${id}/register`, { note });
    }

    async cancelActivityRegistration(id) {
        return this.post(`/activity/${id}/cancel`);
    }

    async checkinActivity(registrationId) {
        return this.post(`/activity/registrations/${registrationId}/checkin`);
    }

    async getActivityRegistrations(activityId) {
        return this.get(`/activity/${activityId}/registrations`);
    }
}

const api = new ApiService();
