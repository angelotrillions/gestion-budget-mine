import apiClient from './axios'

export const ressourcesAPI = {
  // Get all ressources (catalogue)
  getAllRessources(catalogue = null) {
    const params = catalogue ? { catalogue } : {}
    return apiClient.get('/ressources/', { params })
  },

  // Get one ressource
  getRessource(id) {
    return apiClient.get(`/ressources/${id}`)
  },

  // Create ressource
  createRessource(data) {
    return apiClient.post('/ressources/', data)
  },

  // Update ressource
  updateRessource(id, data) {
    return apiClient.put(`/ressources/${id}`, data)
  },

  // Delete ressource
  deleteRessource(id) {
    return apiClient.delete(`/ressources/${id}`)
  }
}
