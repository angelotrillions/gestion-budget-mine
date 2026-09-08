import apiClient from './axios'

export const reportsAPI = {
  // Get dashboard statistics
  getDashboard() {
    return apiClient.get('/reports/dashboard')
  },

  // Get overview of all projects
  getOverview() {
    return apiClient.get('/reports/overview')
  },

  // Get report for specific project with optional date filters
  getProjectReport(projectId, filters = {}) {
    const params = {}
    if (filters.start_date) params.start_date = filters.start_date
    if (filters.end_date) params.end_date = filters.end_date
    if (filters.status) params.status = filters.status
    return apiClient.get(`/reports/project/${projectId}`, { params })
  },

  // Get all demandes with optional status filter
  getAllDemandes(status = null) {
    const params = status ? { status } : {}
    return apiClient.get('/demandes_db/all', { params })
  },

  // Get all actions (historique)
  getAllActions() {
    return apiClient.get('/actions/all')
  }
}
