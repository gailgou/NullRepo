import { reactive, computed } from 'vue'

const state = reactive({
  user: null,
  isLoggedIn: false
})

export function useUserStore() {
  const login = (userData) => {
    state.user = userData
    state.isLoggedIn = true
    localStorage.setItem('user', JSON.stringify(userData))
  }

  const logout = () => {
    state.user = null
    state.isLoggedIn = false
    localStorage.removeItem('user')
  }

  const checkAuth = () => {
    const savedUser = localStorage.getItem('user')
    if (savedUser) {
      state.user = JSON.parse(savedUser)
      state.isLoggedIn = true
      return true
    }
    return false
  }

  const isLoggedIn = computed(() => state.isLoggedIn)
  const user = computed(() => state.user)

  return {
    state,
    login,
    logout,
    checkAuth,
    isLoggedIn,
    user
  }
}
