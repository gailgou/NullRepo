import { defineStore } from 'pinia';
import { ref, computed } from 'vue';

export const useAuthStore = defineStore('auth', () => {
  const currentUser = ref(null);
  const isLoggedIn = computed(() => currentUser.value !== null);

  async function login(username, password) {
    try {
      const result = await window.electronAPI.userLogin(username, password);
      if (result.success) {
        currentUser.value = result.user;
        localStorage.setItem('currentUser', JSON.stringify(result.user));
        return { success: true };
      } else {
        return { success: false, message: result.message };
      }
    } catch (error) {
      return { success: false, message: error.message };
    }
  }

  async function register(username, password, displayName) {
    try {
      const result = await window.electronAPI.userRegister(username, password, displayName);
      if (result.success) {
        return { success: true };
      } else {
        return { success: false, message: result.message };
      }
    } catch (error) {
      return { success: false, message: error.message };
    }
  }

  function logout() {
    currentUser.value = null;
    localStorage.removeItem('currentUser');
  }

  function checkAuth() {
    const stored = localStorage.getItem('currentUser');
    if (stored) {
      currentUser.value = JSON.parse(stored);
    }
  }

  return {
    currentUser,
    isLoggedIn,
    login,
    register,
    logout,
    checkAuth,
  };
});
