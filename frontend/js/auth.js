class AuthManager {
    constructor() {
        this.currentUser = null;
        this.isAuthenticated = false;
        this.init();
    }

    init() {
        const token = api.getToken();
        if (token) {
            this.isAuthenticated = true;
            this.loadProfile();
        }

        window.addEventListener('auth:logout', () => {
            this.logout();
        });
    }

    async loadProfile() {
        try {
            const data = await api.getProfile();
            this.currentUser = data.user;
            this.isAuthenticated = true;
            window.dispatchEvent(new CustomEvent('auth:login', { detail: { user: this.currentUser } }));
            return this.currentUser;
        } catch (error) {
            this.logout();
            return null;
        }
    }

    async login(username, password) {
        try {
            const data = await api.login(username, password);
            this.currentUser = data.user;
            this.isAuthenticated = true;
            window.dispatchEvent(new CustomEvent('auth:login', { detail: { user: this.currentUser } }));
            return data;
        } catch (error) {
            throw error;
        }
    }

    async register(userData) {
        try {
            const data = await api.register(userData);
            return data;
        } catch (error) {
            throw error;
        }
    }

    logout() {
        api.clearToken();
        this.currentUser = null;
        this.isAuthenticated = false;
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
