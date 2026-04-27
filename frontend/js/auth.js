class AuthManager {
    constructor() {
        this.currentUser = null;
        this.isAuthenticated = false;
    }

    async init() {
        const token = api.getToken();
        if (token) {
            this.isAuthenticated = true;
            try {
                await this.loadProfile();
            } catch (error) {
                this.clearAuth();
            }
        }
    }

    async loadProfile() {
        const data = await api.getProfile();
        this.currentUser = data.user;
        this.isAuthenticated = true;
        window.dispatchEvent(new CustomEvent('auth:login', { detail: { user: this.currentUser } }));
        return this.currentUser;
    }

    async login(username, password) {
        const data = await api.login(username, password);
        this.currentUser = data.user;
        this.isAuthenticated = true;
        window.dispatchEvent(new CustomEvent('auth:login', { detail: { user: this.currentUser } }));
        return data;
    }

    async register(userData) {
        return await api.register(userData);
    }

    clearAuth() {
        api.clearToken();
        this.currentUser = null;
        this.isAuthenticated = false;
    }

    logout() {
        this.clearAuth();
        window.dispatchEvent(new CustomEvent('auth:logout'));
    }

    isAdmin() {
        return this.currentUser && this.currentUser.role === 'admin';
    }

    getCurrentUser() {
        return this.currentUser;
    }
}

const auth = new AuthManager();
