import apiClient from './axios'

export const activitiesAPI = {
  // Get all activities (global)
  getAll() {
    return apiClient.get('/activities/all')
  },

  // Get all activities for a project
  getAllActivities(projetId) {
    return apiClient.get(`/activities/${projetId}`)
  },

  // Get single activity by ID
  getActivity(activiteId) {
    return apiClient.get(`/activities/item/${activiteId}`)
  },

  // Create new activity
  createActivity(projetId, data) {
    return apiClient.post(`/activities/${projetId}`, data)
  },

  // Update activity
  updateActivity(activiteId, data) {
    return apiClient.put(`/activities/${activiteId}`, data)
  },

  // Delete activity
  deleteActivity(activiteId) {
    return apiClient.delete(`/activities/${activiteId}`)
  },

  // Reset AUTO_INCREMENT IDs to 1
  resetActivityIds() {
    return apiClient.post('/activities/reset-ids')
  }
}
