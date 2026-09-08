import apiClient from './axios'

export const authAPI = {
  // Login
  login(email, password) {
    return apiClient.post('/auth/login', { email, password })
  },

  // Signup
  signup(nom, prenom, email, password) {
    return apiClient.post('/auth/signup', { nom, prenom, email, password })
  },

  // Get my role
  getMyRole() {
    return apiClient.get('/roles/me')
  },

  // Upload avatar
  uploadAvatar(file) {
    const formData = new FormData()
    formData.append('avatar', file)
    return apiClient.post('/utilisateurs/me/avatar', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  }
}
