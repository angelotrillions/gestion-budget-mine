import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useNavigationStore = defineStore('navigation', () => {
  // State - contexte de navigation actuel
  const projetNom = ref('')
  const activiteNom = ref('')

  // Actions
  function setProjet(nom) {
    projetNom.value = nom || ''
  }

  function setActivite(nom) {
    activiteNom.value = nom || ''
  }

  function clearContext() {
    projetNom.value = ''
    activiteNom.value = ''
  }

  return {
    projetNom,
    activiteNom,
    setProjet,
    setActivite,
    clearContext
  }
})
