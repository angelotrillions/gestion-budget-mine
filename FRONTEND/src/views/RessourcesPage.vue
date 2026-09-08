<template>
  <div class="ressources-page">
    <!-- Navbar -->
    <nav class="navbar">
      <div class="nav-content">
        <div class="logo-container">
          <img src="/logo.png" alt="CEDII Logo" class="logo" />
          <span class="app-name">Gestion de Budget</span>
        </div>
        <div class="breadcrumb-wrapper">
          <Breadcrumb />
        </div>
        <div class="nav-right">
          <div class="user-info-container">
            <div class="user-avatar">
              <svg viewBox="0 0 24 24" fill="currentColor" width="20" height="20">
                <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/>
              </svg>
            </div>
            <div class="user-details">
              <span class="user-email">{{ authStore.user?.email || 'Utilisateur' }}</span>
              <span v-if="authStore.role" class="user-role">{{ authStore.role }}</span>
            </div>
          </div>
        </div>
      </div>
    </nav>

    <!-- Main Content -->
    <main class="main-content">
      <div class="container">
        <!-- Header -->
        <div class="page-header">
          <div>
            <h1>📦 Catalogue de Ressources</h1>
            <p class="subtitle">Gestion des ressources disponibles (Admin uniquement)</p>
          </div>
          <div class="header-buttons">
            <button @click="openCreateModal()" class="btn btn-primary">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width: 20px; height: 20px; margin-right: 8px;">
                <line x1="12" y1="5" x2="12" y2="19"></line>
                <line x1="5" y1="12" x2="19" y2="12"></line>
              </svg>
              Ajouter une Ressource
            </button>
          </div>
        </div>

        <!-- Filters & Search -->
        <div class="filters-section">
          <div class="search-box">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="11" cy="11" r="8"></circle>
              <path d="m21 21-4.35-4.35"></path>
            </svg>
            <input
              v-model="searchQuery"
              type="text"
              placeholder="Rechercher une ressource..."
            />
          </div>
          <div class="filter-group">
            <label>Catalogue:</label>
            <select v-model="filterCatalogue">
              <option value="">Tous</option>
              <option value="HUMAINE">HUMAINE</option>
              <option value="MATERIELLE">MATERIELLE</option>
              <option value="FINANCIERE">FINANCIERE</option>
            </select>
          </div>
        </div>

        <!-- Stats -->
        <div class="stats-row">
          <div class="stat-mini stat-info">
            <span class="stat-label">Total Ressources</span>
            <span class="stat-value">{{ ressources.length }}</span>
          </div>
          <div class="stat-mini stat-success">
            <span class="stat-label">Humaines</span>
            <span class="stat-value">{{ ressources.filter(r => r.catalogue === 'HUMAINE').length }}</span>
          </div>
          <div class="stat-mini stat-warning">
            <span class="stat-label">Matérielles</span>
            <span class="stat-value">{{ ressources.filter(r => r.catalogue === 'MATERIELLE').length }}</span>
          </div>
          <div class="stat-mini stat-primary">
            <span class="stat-label">Financières</span>
            <span class="stat-value">{{ ressources.filter(r => r.catalogue === 'FINANCIERE').length }}</span>
          </div>
        </div>

        <!-- Loading -->
        <div v-if="loading" class="loading-state">
          <div class="spinner"></div>
          <p>Chargement des ressources...</p>
        </div>

        <!-- Error -->
        <div v-else-if="error" class="error-state">
          <p>{{ error }}</p>
        </div>

        <!-- Ressources Table -->
        <div v-else class="table-card">
          <div v-if="filteredRessources.length === 0" class="empty-state">
            <h3>Aucune ressource trouvée</h3>
            <p v-if="searchQuery || filterCatalogue">Essayez de modifier les filtres</p>
            <p v-else>Créez votre première ressource dans le catalogue</p>
            <button @click="openCreateModal()" class="btn btn-primary">Créer une ressource</button>
          </div>

          <table v-else class="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Désignation</th>
                <th>Description</th>
                <th>Catalogue</th>
                <th>Unité</th>
                <th>Durée de Vie (mois)</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="ressource in filteredRessources" :key="ressource.id">
                <td class="text-center">{{ ressource.id }}</td>
                <td class="font-bold">{{ ressource.designation }}</td>
                <td>{{ ressource.description || '-' }}</td>
                <td>
                  <span class="badge" :class="getCatalogueClass(ressource.catalogue)">
                    {{ ressource.catalogue || 'N/A' }}
                  </span>
                </td>
                <td>{{ ressource.unite || '-' }}</td>
                <td class="text-center">{{ ressource.duree_vie_estim || '-' }}</td>
                <td>
                  <div class="action-buttons">
                    <button
                      @click="openEditModal(ressource)"
                      class="btn-icon "
                      title="Modifier"
                    >
<svg viewBox="0 0 24 24" fill="none" stroke="#0044C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z"></path></svg>
</button>
                    <button
                      @click="confirmDelete(ressource)"
                      class="btn-icon "
                      title="Supprimer"
                    >
<svg viewBox="0 0 24 24" fill="none" stroke="#C71616" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line></svg>
</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </main>

    <!-- Create/Edit Modal -->
    <Modal v-if="showModal" @close="closeModal">
      <template #header>{{ isEditMode ? 'Modifier la Ressource' : 'Nouvelle Ressource' }}</template>
      <template #body>
        <form @submit.prevent="handleSubmit">
          <div class="form-section">
            <h3 class="section-title">Informations de la Ressource</h3>

            <div class="form-group">
              <label>Désignation *</label>
              <input
                v-model="form.designation"
                type="text"
                required
                placeholder="Ex: Ordinateur Portable HP EliteBook"
              />
            </div>

            <div class="form-group">
              <label>Description</label>
              <textarea
                v-model="form.description"
                rows="3"
                placeholder="Description détaillée de la ressource..."
              ></textarea>
            </div>

            <div class="form-row">
              <div class="form-group">
                <label>Catalogue *</label>
                <select v-model="form.catalogue" required>
                  <option value="">-- Sélectionner --</option>
                  <option value="HUMAINE">HUMAINE</option>
                  <option value="MATERIELLE">MATERIELLE</option>
                  <option value="FINANCIERE">FINANCIERE</option>
                </select>
              </div>
              <div class="form-group">
                <label>Unité</label>
                <input
                  v-model="form.unite"
                  type="text"
                  placeholder="Ex: pièce, kg, heure..."
                />
              </div>
            </div>

            <div class="form-group">
              <label>Durée de Vie Estimée (mois)</label>
              <input
                v-model.number="form.duree_vie_estim"
                type="number"
                min="0"
                placeholder="Ex: 36"
              />
            </div>
          </div>

          <div class="modal-footer">
            <button type="button" @click="closeModal" class="btn btn-secondary">Annuler</button>
            <button type="submit" class="btn btn-primary" :disabled="submitting">
              {{ submitting ? 'En cours...' : (isEditMode ? 'Modifier' : 'Créer') }}
            </button>
          </div>
        </form>
      </template>
    </Modal>

    <!-- Delete Confirmation Modal -->
    <Modal v-if="showDeleteModal" @close="showDeleteModal = false">
      <template #header>⚠️ Confirmer la Suppression</template>
      <template #body>
        <div class="confirmation-content">
          <p>Êtes-vous sûr de vouloir supprimer cette ressource ?</p>
          <div class="confirmation-details">
            <strong>{{ ressourceToDelete?.designation }}</strong>
          </div>
          <p class="warning-text">Cette action est irréversible.</p>
        </div>
        <div class="modal-footer">
          <button @click="showDeleteModal = false" class="btn btn-secondary">Annuler</button>
          <button @click="handleDelete" class="btn btn-danger" :disabled="submitting">
            {{ submitting ? 'Suppression...' : 'Supprimer' }}
          </button>
        </div>
      </template>
    </Modal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { ressourcesAPI } from '@/api/ressources'
import Breadcrumb from '@/components/Breadcrumb.vue'
import Modal from '@/components/Modal.vue'

// Stores
const authStore = useAuthStore()

// State
const ressources = ref([])
const loading = ref(false)
const error = ref(null)
const searchQuery = ref('')
const filterCatalogue = ref('')

// Modal state
const showModal = ref(false)
const showDeleteModal = ref(false)
const isEditMode = ref(false)
const submitting = ref(false)
const ressourceToDelete = ref(null)

// Form
const form = ref({
  designation: '',
  description: '',
  catalogue: 'MATERIELLE',
  unite: '',
  duree_vie_estim: null
})

// Computed
const filteredRessources = computed(() => {
  let result = ressources.value

  // Filter by search query
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(r =>
      r.designation.toLowerCase().includes(query) ||
      (r.description && r.description.toLowerCase().includes(query))
    )
  }

  // Filter by catalogue
  if (filterCatalogue.value) {
    result = result.filter(r => r.catalogue === filterCatalogue.value)
  }

  return result
})

// Functions
async function loadRessources() {
  loading.value = true
  error.value = null
  try {
    const response = await ressourcesAPI.getAllRessources()
    ressources.value = response.data
  } catch (err) {
    error.value = err.response?.data?.msg || 'Erreur lors du chargement des ressources'
    console.error('Error loading ressources:', err)
  } finally {
    loading.value = false
  }
}

function openCreateModal() {
  isEditMode.value = false
  form.value = {
    designation: '',
    description: '',
    catalogue: 'MATERIELLE',
    unite: '',
    duree_vie_estim: null
  }
  showModal.value = true
}

function openEditModal(ressource) {
  isEditMode.value = true
  form.value = {
    id: ressource.id,
    designation: ressource.designation,
    description: ressource.description || '',
    catalogue: ressource.catalogue || 'MATERIELLE',
    unite: ressource.unite || '',
    duree_vie_estim: ressource.duree_vie_estim || null
  }
  showModal.value = true
}

function closeModal() {
  showModal.value = false
  isEditMode.value = false
  form.value = {
    designation: '',
    description: '',
    catalogue: 'MATERIELLE',
    unite: '',
    duree_vie_estim: null
  }
}

async function handleSubmit() {
  submitting.value = true
  try {
    const data = {
      designation: form.value.designation,
      description: form.value.description || null,
      catalogue: form.value.catalogue,
      unite: form.value.unite || null,
      duree_vie_estim: form.value.duree_vie_estim || null
    }

    if (isEditMode.value) {
      await ressourcesAPI.updateRessource(form.value.id, data)
    } else {
      await ressourcesAPI.createRessource(data)
    }

    await loadRessources()
    closeModal()
  } catch (err) {
    alert(err.response?.data?.msg || 'Erreur lors de l\'enregistrement')
    console.error('Error saving ressource:', err)
  } finally {
    submitting.value = false
  }
}

function confirmDelete(ressource) {
  ressourceToDelete.value = ressource
  showDeleteModal.value = true
}

async function handleDelete() {
  submitting.value = true
  try {
    await ressourcesAPI.deleteRessource(ressourceToDelete.value.id)
    await loadRessources()
    showDeleteModal.value = false
    ressourceToDelete.value = null
  } catch (err) {
    alert(err.response?.data?.msg || 'Erreur lors de la suppression')
    console.error('Error deleting ressource:', err)
  } finally {
    submitting.value = false
  }
}

function getCatalogueClass(catalogue) {
  const map = {
    'HUMAINE': 'badge-success',
    'MATERIELLE': 'badge-warning',
    'FINANCIERE': 'badge-primary'
  }
  return map[catalogue] || 'badge-default'
}

// Lifecycle
onMounted(async () => {
  await loadRessources()
})
</script>

<style scoped>
/* Inherit global styles - Same structure as DemandesPage */

.confirmation-content {
  padding: 20px 0;
}

.confirmation-details {
  background-color: #f8f9fa;
  padding: 15px;
  border-radius: 8px;
  margin: 15px 0;
  border-left: 4px solid #ff4444;
}

.warning-text {
  color: #ff4444;
  font-weight: 500;
  margin-top: 15px;
}
</style>



