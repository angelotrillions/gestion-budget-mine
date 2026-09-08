import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authAPI } from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
  // State
  const token = ref(localStorage.getItem('access_token') || null)
  const user = ref(null)
  const role = ref(null)
  const loading = ref(false)
  const error = ref(null)

  // Getters
  const isAuthenticated = computed(() => !!token.value)

  // Actions
  async function login(email, password) {
    loading.value = true
    error.value = null
    try {
      console.log('Login attempt:', { email })
      const response = await authAPI.login(email, password)
      console.log('Login response:', response.data)
      token.value = response.data.access_token
      localStorage.setItem('access_token', token.value)

      // Fetch user role after login
      await fetchMyRole()

      return { success: true }
    } catch (err) {
      console.error('Login error:', err)
      console.error('Error response:', err.response)
      error.value = err.response?.data?.msg || err.message || 'Erreur de connexion'
      return { success: false, error: error.value }
    } finally {
      loading.value = false
    }
  }

  async function signup(nom, prenom, email, password) {
    loading.value = true
    error.value = null
    try {
      console.log('Signup attempt:', { nom, prenom, email })
      const response = await authAPI.signup(nom, prenom, email, password)
      console.log('Signup response:', response.data)
      return { success: true, data: response.data }
    } catch (err) {
      console.error('Signup error:', err)
      console.error('Error response:', err.response)
      error.value = err.response?.data?.msg || err.message || 'Erreur lors de l\'inscription'
      return { success: false, error: error.value }
    } finally {
      loading.value = false
    }
  }

  async function fetchMyRole() {
    try {
      const response = await authAPI.getMyRole()
        user.value = {
        id: response.data.id,
        nom: response.data.nom,
        prenom: response.data.prenom,
        email: response.data.email,
        avatar_url: response.data.avatar_url
      }
      role.value = response.data.role
    } catch (err) {
      console.error('Erreur récupération rôle:', err)
    }
  }

  function logout() {
    token.value = null
    user.value = null
    role.value = null
    localStorage.removeItem('access_token')
  }

  async function updateAvatar(file) {
    try {
      const response = await authAPI.uploadAvatar(file)
      if (user.value && response.data.avatar_url) {
        user.value.avatar_url = response.data.avatar_url
      }
      return response.data
    } catch (err) {
      throw err
    }
  }

  return {
    token,
    user,
    role,
    loading,
    error,
    isAuthenticated,
    login,
    signup,
    logout,
    fetchMyRole,
    updateAvatar
  }
})
