import apiClient from './axios'

export const usersAPI = {
  // Get all users (Admin only)
  getAllUsers() {
    return apiClient.get('/admin/users')
  },

  // Create a new user (Admin only)
  createUser(data) {
    // Backend will assign a temporary password and hash it
    return apiClient.post('/admin/users', data)
  },

  // Update a user (Admin only)
  updateUser(id, data) {
    return apiClient.put(`/admin/users/${id}`, data)
  },

  // Delete a user (Admin only)
  deleteUser(id) {
    return apiClient.delete(`/admin/users/${id}`)
  }
}