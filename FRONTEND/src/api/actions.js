import apiClient from './axios'

export const actionsAPI = {
  // Get all actions for an activity
  getActions(activiteId) {
    return apiClient.get(`/actions/${activiteId}`)
  },

  // Get stats for an activity (pure backend data)
  getStats(activiteId) {
    return apiClient.get(`/actions/stats/${activiteId}`)
  },

  // Get all actions (global)
  getAllActions() {
    return apiClient.get('/actions/all')
  },

  // Create new action (ENTREE or SORTIE)
  createAction(activiteId, data) {
    return apiClient.post(`/actions/${activiteId}`, data)
  },

  // Update an action
  updateAction(actionId, data) {
    return apiClient.put(`/actions/${actionId}`, data)
  },

  // Delete an action
  deleteAction(actionId) {
    return apiClient.delete(`/actions/${actionId}`)
  },

  // Reset AUTO_INCREMENT IDs to 1
  resetActionIds() {
    return apiClient.post('/actions/reset-ids')
  }
}
