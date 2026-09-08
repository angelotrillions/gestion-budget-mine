import apiClient from './axios'

export const projectsAPI = {
  // Get all projects
  getAllProjects() {
    return apiClient.get('/projects/')
  },

  // Get single project by ID
  getProject(projectId) {
    return apiClient.get(`/projects/${projectId}`)
  },

  // Create new project
  createProject(data) {
    return apiClient.post('/projects/', data)
  },

  // Update project
  updateProject(projectId, data) {
    return apiClient.put(`/projects/${projectId}`, data)
  },

  // Delete project
  deleteProject(projectId) {
    return apiClient.delete(`/projects/${projectId}`)
  },

  // Reset AUTO_INCREMENT IDs to 1
  resetProjectIds() {
    return apiClient.post('/projects/reset-ids')
  },

  // Get projects statistics
  getStats() {
    return apiClient.get('/projects/stats')
  }
}
