import apiClient from './axios'

export const dashboardAPI = {
  // STEP 1: Budget Overview
  getOverview() {
    return apiClient.get('/dashboard/overview')
  },

  // STEP 2: Reporting & Budget Evolution
  getReports(filters = {}) {
    const params = {}
    if (filters.type) params.type = filters.type
    if (filters.statut) params.statut = filters.statut
    return apiClient.get('/dashboard/reports', { params })
  },

  // STEP 3: Detailed Resources
  getRessources() {
    return apiClient.get('/dashboard/ressources')
  },

  // STEP 4: Alerts & Notifications
  getAlerts() {
    return apiClient.get('/dashboard/alerts')
  },

  // STEP 5: History / Audit
  getHistory(filters = {}) {
    const params = {}
    if (filters.date_debut) params.date_debut = filters.date_debut
    if (filters.date_fin) params.date_fin = filters.date_fin
    if (filters.utilisateur_id) params.utilisateur_id = filters.utilisateur_id
    if (filters.search) params.search = filters.search

    return apiClient.get('/dashboard/history', { params })
  },

  // Retrieve user list for history filters
  getHistoryUsers() {
    return apiClient.get('/dashboard/users')
  },

  // STEP 6: Ongoing Projects & Activities
  getActive() {
    return apiClient.get('/dashboard/active')
  },

  // STEP 7: KPI & Budget Gap
  getKPI() {
    return apiClient.get('/dashboard/kpi')
  }
}
