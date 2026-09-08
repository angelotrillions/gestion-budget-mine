import apiClient from './axios'

export const demandesAPI = {
  // Get all demandes for an activity
  getDemandes(activiteId) {
    return apiClient.get(`/demandes_db/${activiteId}`)
  },

  // Get all demandes (global, with optional status filter)
  getAllDemandes(status = null) {
    const params = status ? { status } : {}
    return apiClient.get('/demandes_db/all', { params })
  },

  // Get one demande
  getDemande(id) {
    return apiClient.get(`/demandes_db/one/${id}`)
  },

  // Create demande
  createDemande(activiteId, data) {
    return apiClient.post(`/demandes_db/${activiteId}`, data)
  },

  // Approve demande
  approveDemande(id) {
    return apiClient.post(`/demandes_db/approve/${id}`)
  },

  // Reject demande
  rejectDemande(id) {
    return apiClient.post(`/demandes_db/reject/${id}`)
  },

  // Update demande
  updateDemande(id, data) {
    return apiClient.put(`/demandes_db/update/${id}`, data)
  },

  // Delete demande
  deleteDemande(id) {
    return apiClient.delete(`/demandes_db/delete/${id}`)
  }
}
