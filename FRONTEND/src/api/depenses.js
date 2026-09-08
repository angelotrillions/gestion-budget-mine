import apiClient from './axios'

export const depensesAPI = {
  /**
   * Lister les dépenses d'une activité
   * @param {number} activiteId
   * @param {object} params  - options: { type, categorie }
   *   type      : 'ENTREE' | 'SORTIE' (filtre sur le type de transaction)
   *   categorie : ex. 'Formation', 'Achat' … (filtre sur la catégorie)
   */
  getDepenses(activiteId, params = {}) {
    return apiClient.get(`/depenses/${activiteId}`, { params })
  },

  /**
   * Récupérer toutes les catégories distinctes utilisées dans une activité
   * @param {number} activiteId
   */
  getCategories(activiteId) {
    return apiClient.get(`/depenses/categories/${activiteId}`)
  },

  /**
   * Créer une dépense directe (sans passer par une Action)
   * @param {number} activiteId
   * @param {object} data  - { montant, type, date?, id_action? }
   */
  createDepense(activiteId, data) {
    return apiClient.post(`/depenses/${activiteId}`, data)
  }
}
