<template>
  <div class="actions-page">
    <!-- Navbar -->
    <nav class="navbar">
      <div class="nav-content">
        <div class="logo-container">
          <img src="/logo.png" alt="CEDII Logo" class="logo" />
          <span class="app-name">Gestion de Budget</span>
        </div>
        <!-- Breadcrumb Navigation -->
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
            <h1>Dépenses - {{ stats.nom_activite }}</h1>
            <p class="subtitle">Comptabilité et transactions de l'activité</p>
          </div>
          <div class="header-buttons">
            <button
              v-if="selectedCount > 0"
              @click="confirmBulkDelete"
              class="btn-danger-outline"
              :title="`Supprimer ${selectedCount} action(s)`"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
                <polyline points="3 6 5 6 21 6"></polyline>
                <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
              </svg>
              Supprimer ({{ selectedCount }})
            </button>
            <button @click="openCreateModal" class="btn-primary">Nouvelle Action</button>
          </div>
        </div>

        <!-- Loading State -->
        <div v-if="loading" class="loading-state">
          <div class="spinner"></div>
          <p>Chargement des actions...</p>
        </div>

        <!-- Error State -->
        <div v-else-if="error" class="error-state">
          <p>{{ error }}</p>
          <button @click="loadActions" class="btn-retry">Réessayer</button>
        </div>

        <!-- Actions List -->
        <div v-else>
          <!-- Stats Cards -->
          <div class="stats-row">
            <div class="stat-mini stat-info">
              <span class="stat-label">Total Actions</span>
              <span class="stat-value">{{ stats.total_actions }}</span>
            </div>
            <div class="stat-mini stat-success">
              <span class="stat-label">Entrées (Recettes)</span>
              <span class="stat-value">{{ formatCurrency(stats.total_entrees) }}</span>
            </div>
            <div class="stat-mini stat-danger">
              <span class="stat-label">Sorties (Dépenses)</span>
              <span class="stat-value">{{ formatCurrency(stats.total_sorties) }}</span>
            </div>
            <div class="stat-mini stat-warning">
              <span class="stat-label">Solde Net</span>
              <span class="stat-value" :class="stats.solde_net >= 0 ? 'positive' : 'negative'">{{ formatCurrency(stats.solde_net) }}</span>
            </div>
          </div>

          <!-- Search Bar and Filters -->
          <SearchBar
            :initialSearchQuery="searchQuery"
            :initialSelectedType="selectedType"
            :initialSelectedCategory="selectedCategory"
            :filterTypeOptions="actionTypeOptions"
            :filterCategoryOptions="actionCategoryOptions"
            :showStatusFilter="false"
            placeholder="Rechercher par nom, description ou n° d'action..."
            @search="handleSearchAndFilter"
          />

          <!-- Actions Table -->
          <div class="table-card">
            <div v-if="filteredActions.length === 0" class="empty-state">
              <h3>Aucune action</h3>
              <p>Commencez par enregistrer votre première action (entrée ou sortie d'argent)</p>
              <button @click="openCreateModal" class="btn-primary">Créer une action</button>
            </div>

            <table v-else class="actions-table">
              <thead>
                <tr>
                  <th class="checkbox-header">
                    <input
                      type="checkbox"
                      v-model="selectAll"
                      @change="toggleSelectAll"
                      class="checkbox-input"
                      title="Tout sélectionner"
                    />
                  </th>
                  <th>Numéro d'action</th>
                  <th>Nom</th>
                  <th>Type</th>
                  <th>Montant</th>
                  <th>Date</th>
                  <th>Catégorie</th>
                  <th class="actions-header">Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="action in filteredActions" :key="action.id" class="action-row">
                  <td class="checkbox-cell">
                    <input
                      type="checkbox"
                      :checked="selectedActions.includes(action.id)"
                      @change="toggleSelectAction(action.id)"
                      class="checkbox-input"
                    />
                  </td>
                  <td>{{ formatActionNumber(action.id) }}</td>
                  <td class="action-name">{{ action.nom || 'N/A' }}</td>
                  <td>
                    <span class="type-badge" :class="action.type === 'ENTREE' ? 'type-entree' : 'type-sortie'">
                      {{ action.type === 'ENTREE' ? 'Entrée' : 'Sortie' }}
                    </span>
                  </td>
                  <td :class="action.type === 'ENTREE' ? 'text-success' : 'text-danger'">
                    {{ formatCurrency(action.montant) }}
                  </td>
                  <td>{{ formatDate(action.date) }}</td>
                  <td>{{ action.categorie || '-' }}</td>
                  <td class="actions-cell">
                    <div class="action-buttons">
                      <button @click="editAction(action)" class="btn-action btn-edit" title="Modifier">
                        <svg viewBox="0 0 24 24" fill="none" stroke="#0044C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                          <path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z"></path>
                        </svg>
                      </button>
                      <button @click="confirmDelete(action)" class="btn-action btn-delete" title="Supprimer">
                        <svg viewBox="0 0 24 24" fill="none" stroke="#C71616" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                          <polyline points="3 6 5 6 21 6"></polyline>
                          <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                          <line x1="10" y1="11" x2="10" y2="17"></line>
                          <line x1="14" y1="11" x2="14" y2="17"></line>
                        </svg>
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </main>

    <!-- Create/Edit Modal -->
    <div v-if="showModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal-content">
        <div class="modal-header">
          <h2>{{ isEditMode ? "Modifier l'Action" : 'Nouvelle Action' }}</h2>
          <button @click="closeModal" class="btn-close">✕</button>
        </div>

        <form @submit.prevent="handleSubmit">
          <div class="form-group">
            <label for="nom">Nom de l'Action</label>
            <input
              id="nom"
              v-model="form.nom"
              type="text"
              placeholder="Ex: Achat de fournitures"
            />
          </div>

          <div class="form-group">
            <label for="description">Description</label>
            <textarea
              id="description"
              v-model="form.description"
              rows="2"
              placeholder="Description détaillée"
            ></textarea>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label for="type">Type *</label>
              <select id="type" v-model="form.type" required>
                <option value="">-- Choisir --</option>
                <option value="ENTREE">ENTREE (Argent reçu)</option>
                <option value="SORTIE">SORTIE (Dépense)</option>
              </select>
            </div>

            <div class="form-group">
              <label for="montant">Montant (Ar) *</label>
              <input
                id="montant"
                v-model.number="form.montant"
                type="number"
                min="1"
                placeholder="Ex: 500000"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label for="categorie">Catégorie</label>
              <input
                id="categorie"
                v-model="form.categorie"
                type="text"
                list="categoriesList"
                placeholder="Ex: Formation, Achat, Service, Autre"
              />
              <datalist id="categoriesList">
                <option v-for="cat in existingCategories" :key="cat" :value="cat" />
              </datalist>
            </div>

            <div class="form-group">
              <label for="date">Date</label>
              <input
                id="date"
                v-model="computedDateAction"
                type="text"
                placeholder="JJ/MM/AAAA"
              />
              <small class="form-text text-muted">Format: JJ/MM/AAAA</small>
            </div>
          </div>

          <div class="form-group">
            <label for="piece">Pièce Justificative</label>
            <input
              id="piece"
              v-model="form.piece"
              type="text"
              placeholder="Ex: Facture #1234"
            />
          </div>

          <div v-if="modalError" class="error-message">
            {{ modalError }}
          </div>

          <div class="modal-footer">
            <button type="button" @click="closeModal" class="btn-secondary">Annuler</button>
            <button type="submit" class="btn-primary" :disabled="submitting">
              {{ submitting ? 'Enregistrement...' : (isEditMode ? 'Modifier' : 'Créer') }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Delete Confirmation Modal -->
    <div v-if="showDeleteModal" class="modal-overlay" @click.self="closeDeleteModal">
      <div class="modal-content modal-small">
        <div class="modal-header">
          <h2>Supprimer l'Action</h2>
          <button @click="closeDeleteModal" class="btn-close">✕</button>
        </div>

        <p class="delete-warning">
          Êtes-vous sûr de vouloir supprimer l'action
          <strong>"{{ actionToDelete?.nom || 'N/A' }}"</strong> ?
        </p>
        <p class="delete-info">Cette action est irréversible et ajustera le budget réel de l'activité.</p>

        <div v-if="modalError" class="error-message">
          {{ modalError }}
        </div>

        <div class="modal-footer">
          <button @click="closeDeleteModal" class="btn-secondary">Annuler</button>
          <button @click="handleDelete" class="btn-danger" :disabled="submitting">
            {{ submitting ? 'Suppression...' : 'Supprimer' }}
          </button>
        </div>
      </div>
    </div>

    <!-- Bulk Delete Confirmation Modal -->
    <div v-if="showBulkDeleteModal" class="modal-overlay" @click.self="closeBulkDeleteModal">
      <div class="modal-content modal-small">
        <div class="modal-header">
          <h2>Suppression Multiple</h2>
          <button @click="closeBulkDeleteModal" class="btn-close">✕</button>
        </div>

        <p class="delete-warning">
          Êtes-vous sûr de vouloir supprimer
          <strong>{{ selectedCount }} action(s)</strong> ?
        </p>
        <p class="delete-info">Cette action est irréversible et ajustera le budget réel de l'activité.</p>

        <div v-if="modalError" class="error-message">
          {{ modalError }}
        </div>

        <div class="modal-footer">
          <button @click="closeBulkDeleteModal" class="btn-secondary">Annuler</button>
          <button @click="handleBulkDelete" class="btn-danger" :disabled="submitting">
            {{ submitting ? 'Suppression...' : `Supprimer ${selectedCount} action(s)` }}
          </button>
        </div>
      </div>
    </div>


  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useNavigationStore } from '@/stores/navigation'
import { actionsAPI } from '@/api/actions'
import Breadcrumb from '@/components/Breadcrumb.vue'
import SearchBar from '@/components/SearchBar.vue'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const navigationStore = useNavigationStore()

const activiteId = ref(parseInt(route.params.activiteId))
const projetId = ref(parseInt(route.params.projetId))

const actions = ref([])
const stats = ref({
  total_actions: 0,
  total_entrees: 0,
  total_sorties: 0,
  solde_net: 0,
  budget_previsionnel: 0,
  budget_reel: 0,
  nom_activite: 'Chargement...',
  id_projet: null,
  nom_projet: ''
})
const loading = ref(true)
const error = ref(null)

// Filtering and Search Logic
// These refs track the current state of search and filter inputs
const searchQuery = ref('')
const selectedType = ref('')
const selectedCategory = ref('')

const actionTypeOptions = ref([
  { value: 'ENTREE', label: 'Entrée' },
  { value: 'SORTIE', label: 'Sortie' }
])

// Les catégories du filtre dépendent dynamiquement des catégories saisies dans le formulaire
const actionCategoryOptions = computed(() => {
  const categoriesSet = new Set()

  actions.value.forEach(action => {
    if (action.categorie && action.categorie.trim()) {
      categoriesSet.add(action.categorie.trim())
    }
  })

  // Si aucune catégorie n'a encore été saisie, proposer les catégories de base en français
  if (categoriesSet.size === 0) {
    return [
      { value: 'Formation', label: 'Formation' },
      { value: 'Achat', label: 'Achat' },
      { value: 'Service', label: 'Service' },
      { value: 'Autre', label: 'Autre' }
    ]
  }

  return Array.from(categoriesSet)
    .sort((a, b) => a.localeCompare(b, 'fr', { sensitivity: 'base' }))
    .map(cat => ({
      value: cat,
      label: cat
    }))
})

// Suggestions automatiques pour le champ catégorie du formulaire
const existingCategories = computed(() => {
  const baseDefaults = ['Formation', 'Achat', 'Service', 'Transport', 'Fournitures', 'Autre']
  const set = new Set(baseDefaults)
  actions.value.forEach(a => {
    if (a.categorie && a.categorie.trim()) {
      set.add(a.categorie.trim())
    }
  })
  return Array.from(set).sort((a, b) => a.localeCompare(b, 'fr', { sensitivity: 'base' }))
})

const showModal = ref(false)
const showDeleteModal = ref(false)
const showBulkDeleteModal = ref(false)
const isEditMode = ref(false)
const selectedAction = ref(null)
const actionToDelete = ref(null)
const selectedActions = ref([])
const selectAll = ref(false)
const submitting = ref(false)
const modalError = ref(null)

const form = ref({
  nom: '',
  description: '',
  type: '',
  montant: null,
  categorie: '',
  date: new Date().toISOString().split('T')[0],
  piece: ''
})

const computedDateAction = computed({
  get: () => {
    if (!form.value.date) return '';
    const [year, month, day] = form.value.date.split('-');
    return `${day}/${month}/${year}`;
  },
  set: (value) => {
    if (!value) {
      form.value.date = '';
      return;
    }
    const parts = value.split('/');
    if (parts.length === 3) {
      const [day, month, year] = parts;
      if (day.length === 2 && month.length === 2 && year.length === 4 &&
          !isNaN(day) && !isNaN(month) && !isNaN(year) &&
          parseInt(month) >= 1 && parseInt(month) <= 12 &&
          parseInt(day) >= 1 && parseInt(day) <= 31) {
        form.value.date = `${year}-${month}-${day}`;
      } else {
        console.error("Invalid date format entered for date:", value);
      }
    } else {
       console.error("Invalid date format entered for date:", value);
    }
  }
});

onMounted(async () => {
  await Promise.all([
    loadStats(),
    loadActions()
  ])
})

// Computed
const selectedCount = computed(() => {
  return selectedActions.value.length
})

// Multi-criteria filtering for 'Historique des Actions' (Actions History)
const filteredActions = computed(() => {
  let filtered = actions.value

  // Search by action name, description, or formatted ID
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase().trim()
    filtered = filtered.filter(action =>
      (action.nom && action.nom.toLowerCase().includes(query)) ||
      (action.description && action.description.toLowerCase().includes(query)) ||
      (formatActionNumber(action.id) && formatActionNumber(action.id).toLowerCase().includes(query))
    )
  }

  // Filter by type (Entrée ou Sortie)
  if (selectedType.value) {
    const sel = selectedType.value.toUpperCase()
    filtered = filtered.filter(action => {
      const t = (action.type || '').toUpperCase()
      if (sel === 'ENTREE') return t === 'ENTREE' || t === 'ENTRÉE'
      if (sel === 'SORTIE') return t === 'SORTIE'
      return t === sel
    })
  }

  // Filter by category (case-insensitive)
  if (selectedCategory.value) {
    const selCat = selectedCategory.value.trim().toLowerCase()
    filtered = filtered.filter(action =>
      action.categorie && action.categorie.trim().toLowerCase() === selCat
    )
  }

  return filtered
})

// Si la catégorie sélectionnée n'existe plus dans les options, la réinitialiser
watch(actionCategoryOptions, (newOptions) => {
  if (selectedCategory.value && !newOptions.some(opt => opt.value.toLowerCase() === selectedCategory.value.toLowerCase())) {
    selectedCategory.value = ''
  }
})

// Methods
async function loadStats() {
  try {
    const response = await actionsAPI.getStats(activiteId.value)
    stats.value = response.data
    // Set navigation store for breadcrumb
    navigationStore.setProjet(stats.value.nom_projet)
    navigationStore.setActivite(stats.value.nom_activite)
  } catch (err) {
    console.error('Erreur chargement stats:', err)
  }
}

async function loadActions() {
  loading.value = true
  error.value = null

  try {
    const response = await actionsAPI.getActions(activiteId.value)
    actions.value = response.data || []

    // Reset selections
    selectedActions.value = []
    selectAll.value = false
  } catch (err) {
    console.error('Erreur chargement actions:', err)
    error.value = err.response?.data?.msg || 'Erreur lors du chargement des actions'
  } finally {
    loading.value = false
  }
}

// Handler for SearchBar's emitted search event
// This function updates the filter refs, which triggers the 'filteredActions' computed property.
// Note: Debouncing is typically handled within the SearchBar component or by the reactive nature of Vue computed properties.
function handleSearchAndFilter({ query, type, category }) {
  searchQuery.value = query;
  selectedType.value = type;
  selectedCategory.value = category;
}

function openCreateModal() {
  isEditMode.value = false
  selectedAction.value = null
  form.value = {
    nom: '',
    description: '',
    type: '',
    montant: null,
    categorie: '',
    date: new Date().toISOString().split('T')[0],
    piece: ''
  }
  modalError.value = null
  showModal.value = true
}

function editAction(action) {
  isEditMode.value = true
  selectedAction.value = action
  form.value = {
    nom: action.nom || '',
    description: action.description || '',
    type: action.type || '',
    montant: action.montant || null,
    categorie: action.categorie || '',
    date: action.date || new Date().toISOString().split('T')[0],
    piece: action.piece_justificative || ''
  }
  modalError.value = null
  showModal.value = true
}

function confirmDelete(action) {
  actionToDelete.value = action
  modalError.value = null
  showDeleteModal.value = true
}

function closeModal() {
  showModal.value = false
  modalError.value = null
}

function closeDeleteModal() {
  showDeleteModal.value = false
  actionToDelete.value = null
  modalError.value = null
}





function toggleSelectAll() {
  if (selectAll.value) {
    selectedActions.value = actions.value.map(a => a.id)
  } else {
    selectedActions.value = []
  }
}

function toggleSelectAction(actionId) {
  const index = selectedActions.value.indexOf(actionId)
  if (index > -1) {
    selectedActions.value.splice(index, 1)
  } else {
    selectedActions.value.push(actionId)
  }

  selectAll.value = selectedActions.value.length === actions.value.length
}

function confirmBulkDelete() {
  if (selectedActions.value.length === 0) return
  modalError.value = null
  showBulkDeleteModal.value = true
}

function closeBulkDeleteModal() {
  showBulkDeleteModal.value = false
  modalError.value = null
}

async function handleSubmit() {
  submitting.value = true
  modalError.value = null

  try {
    let response; // Added
    if (isEditMode.value) {
      response = await actionsAPI.updateAction(selectedAction.value.id, form.value) // Modified
    } else {
      response = await actionsAPI.createAction(activiteId.value, form.value) // Modified
    }
    console.log(`API ${isEditMode.value ? 'Update' : 'Create'} Status: ${response.status}`); // Added log
    await Promise.all([loadActions(), loadStats()])
    closeModal()
  } catch (err) {
    console.error('Erreur:', err)
    modalError.value = err.response?.data?.msg || 'Une erreur est survenue'
    console.error(`API Error: ${err.response?.status} - ${err.response?.data?.msg || err.message}`); // Added error log
  } finally {
    submitting.value = false
  }
}

async function handleDelete() {
  submitting.value = true
  modalError.value = null

  try {
    const response = await actionsAPI.deleteAction(actionToDelete.value.id) // Modified
    console.log(`API Delete Status: ${response.status}`); // Added log
    await Promise.all([loadActions(), loadStats()])
    closeDeleteModal()
  } catch (err) {
    console.error('Erreur suppression:', err)
    modalError.value = err.response?.data?.msg || 'Erreur lors de la suppression'
    console.error(`API Error: ${err.response?.status} - ${err.response?.data?.msg || err.message}`); // Added error log
  } finally {
    submitting.value = false
  }
}

async function handleBulkDelete() {
  submitting.value = true
  modalError.value = null

  try {
    const responses = await Promise.all(
      selectedActions.value.map(id => actionsAPI.deleteAction(id))
    )
    console.log(`✅ ${responses.length} actions supprimées`);

    selectedActions.value = []
    selectAll.value = false

    // Refresh data only ONCE at the end
    await Promise.all([loadActions(), loadStats()])
    closeBulkDeleteModal()
  } catch (err) {
    console.error('Erreur suppression multiple:', err)
    modalError.value = err.response?.data?.msg || 'Erreur lors de la suppression multiple'
  } finally {
    submitting.value = false
  }
}

function goToDashboard() {
  router.push('/dashboard')
}

function goToProjects() {
  router.push('/projects')
}

function goBack() {
  router.push(`/activities/${projetId.value}`)
}



function formatCurrency(value) {
  if (value === null || value === undefined) return '0 Ar'
  const absoluteValue = Math.abs(value)
  return new Intl.NumberFormat('fr-MG', {
    style: 'currency',
    currency: 'MGA',
    minimumFractionDigits: 0
  }).format(absoluteValue).replace('MGA', 'Ar')
}

function formatActionNumber(id) {
  if (!id) return '-';
  return `A${id.toString().padStart(3, '0')}`;
}

function formatDate(dateStr) {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleDateString('fr-FR', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric'
  })
}
</script>

<style scoped>
/* Copy styles from ActivitiesPage.vue */
.actions-page {
  min-height: 100vh;
  background: #f5f7fa;
}

/* Navbar */
.navbar {
  background: #ffffff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  padding: 16px 0;
  position: sticky;
  top: 0;
  z-index: 100;
  border-bottom: 3px solid #1e3c72;
}

.nav-content {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo-container {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo {
  height: 60px;
  width: auto;
  object-fit: contain;
}

.app-name {
  color: #1e3c72;
  font-size: 24px;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.breadcrumb-wrapper {
  flex: 1;
  display: flex;
  justify-content: center;
  align-items: center;
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

/* .btn-nav {
  background: transparent;
  color: #1e3c72;
  border: 2px solid #1e3c72;
  padding: 8px 16px;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s;
}

.btn-nav:hover {
  background: #1e3c72;
  color: white;
} */

/* .user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #1e3c72;
  font-size: 14px;
  font-weight: 500;
}

.user-icon {
  display: flex;
  align-items: center;
}

.role-badge {
  background: #1e3c72;
  color: white;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
} */

.nav-right {
  display: flex;
  align-items: center;
  gap: 16px;
  /* border: 4px solid black; */
  margin-left: 150px;
}

.user-info-container {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 16px;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  border-radius: 25px;
  border: 2px solid #dee2e6;
  transition: all 0.3s ease;
  cursor: pointer;
}

.user-info-container:hover {
  background: linear-gradient(135deg, #e9ecef 0%, #dee2e6 100%);
  border-color: #1e3c72;
  box-shadow: 0 2px 8px rgba(30, 60, 114, 0.15);
  transform: translateY(-1px);
}

.user-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.user-details {
  display: flex;
  flex-direction: column;
  gap: 2px;
  align-items: flex-start;
}

.user-email {
  color: #2c3e50;
  font-size: 13px;
  font-weight: 600;
  line-height: 1.2;
  letter-spacing: 0.3px;
}

.user-role {
  background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
  color: white;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  box-shadow: 0 1px 3px rgba(30, 60, 114, 0.3);
}

.role-badge {
  background: #1e3c72;
  color: white;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
}

/* Button Warning (Reset IDs) */
.btn-warning {
  background: linear-gradient(135deg, #ff9800 0%, #f57c00 100%);
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 4px 12px rgba(255, 152, 0, 0.3);
}

.btn-warning:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(255, 152, 0, 0.4);
  background: linear-gradient(135deg, #fb8c00 0%, #ef6c00 100%);
}

.btn-warning:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Main Content */
.main-content {
  padding: 32px 0;
}

.container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 32px;
}

.page-header h1 {
  font-size: 28px;
  color: #1e293b;
  margin-bottom: 8px;
}

.subtitle {
  color: #64748b;
  font-size: 14px;
}

.header-buttons {
  display: flex;
  gap: 12px;
}

.btn-primary {
  background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.2s;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(30, 60, 114, 0.3);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

/* Stats Cards */
.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.stat-mini {
  background: white;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.stat-mini.stat-info {
  border-left: 4px solid #3b82f6;
}

.stat-mini.stat-success {
  border-left: 4px solid #10b981;
}

.stat-mini.stat-danger {
  border-left: 4px solid #ef4444;
}

.stat-mini.stat-warning {
  border-left: 4px solid #f59e0b;
}

.stat-label {
  font-size: 13px;
  color: #64748b;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #1e293b;
}

/* Loading & Error States */
.loading-state,
.error-state,
.empty-state {
  background: white;
  padding: 60px 20px;
  border-radius: 12px;
  text-align: center;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #f1f5f9;
  border-top: 4px solid #1e3c72;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 20px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.btn-retry {
  background: #1e3c72;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
  margin-top: 16px;
}

/* Table */
.table-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.actions-table {
  width: 100%;
  border-collapse: collapse;
}

.actions-table thead {
  background: #f8fafc;
}

.actions-table th {
  padding: 16px;
  text-align: left;
  font-size: 12px;
  font-weight: 700;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  border-bottom: 2px solid #e2e8f0;
}

.actions-table tbody tr {
  border-bottom: 1px solid #f1f5f9;
  transition: background 0.2s;
}

.actions-table tbody tr:hover {
  background: #f8fafc;
}

.actions-table td {
  padding: 16px;
  font-size: 14px;
  color: #475569;
}

.action-name {
  font-weight: 600;
  color: #1e293b;
}

.type-badge {
  display: inline-block;
  padding: 5px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
}

.type-entree {
  background: #d1fae5;
  color: #065f46;
}

.type-sortie {
  background: #fee2e2;
  color: #991b1b;
}

.text-success {
  color: #10b981;
  font-weight: 600;
}

.text-danger {
  color: #ef4444;
  font-weight: 600;
}

.positive {
  color: #10b981;
}

.negative {
  color: #ef4444;
}

/* Modal */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 16px;
  padding: 32px;
  width: 90%;
  max-width: 600px;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.modal-header h2 {
  font-size: 24px;
  color: #1e293b;
}

.btn-close {
  background: none;
  border: none;
  font-size: 28px;
  color: #64748b;
  cursor: pointer;
  line-height: 1;
}

.btn-close:hover {
  color: #1e293b;
}

.form-group {
  margin-bottom: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.form-group label {
  display: block;
  font-size: 14px;
  font-weight: 600;
  color: #475569;
  margin-bottom: 8px;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 10px 14px;
  border: 1.5px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  transition: all 0.2s;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #1e3c72;
  box-shadow: 0 0 0 3px rgba(30, 60, 114, 0.1);
}

.error-message {
  background: #fee2e2;
  color: #991b1b;
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 16px;
  font-size: 14px;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
}

.btn-secondary {
  background: #e2e8f0;
  color: #475569;
  border: none;
  padding: 10px 20px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.2s;
}

.btn-secondary:hover {
  background: #cbd5e1;
}

/* Action Buttons */
.actions-header {
  text-align: center !important;
  width: 120px;
}

.actions-cell {
  text-align: center;
}

.action-buttons {
  display: flex;
  gap: 8px;
  justify-content: center;
  align-items: center;
}

.btn-action {
  width: 32px;
  height: 32px;
  border: none;
  border-radius: 0;
  cursor: pointer;
  background: transparent;
  padding: 0;
  margin: 0 4px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.2s, opacity 0.2s;
  box-shadow: none;
}

.btn-action:hover {
  transform: scale(1.15);
  opacity: 0.8;
}

.btn-action:active {
  transform: scale(0.95);
}

.btn-action svg {
  width: 20px;
  height: 20px;
}

.btn-edit {
  background: transparent;
  color: #0044C7;
}

.btn-delete {
  background: transparent;
  color: #C71616;
}

/* Delete Modal */
.modal-small {
  max-width: 400px;
}

.delete-warning {
  margin: 0 0 16px 0;
  color: #1e293b;
  font-size: 16px;
}

.delete-info {
  margin: 0;
  color: #dc3545;
  font-size: 14px;
  margin-bottom: 16px;
}



.btn-danger:hover:not(:disabled) {
  background: #c82333;
}

.btn-danger:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Checkbox Styles */
.checkbox-header {
  width: 50px;
  text-align: center !important;
}

.checkbox-cell {
  text-align: center;
  vertical-align: middle;
}

.checkbox-input {
  width: 18px;
  height: 18px;
  cursor: pointer;
  accent-color: #1e3c72;
}

.checkbox-input:hover {
  transform: scale(1.1);
}

/* Bulk Delete Button */
.btn-danger-outline {
  background: white;
  color: #dc3545;
  border: 2px solid #dc3545;
  padding: 10px 20px;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  display: flex;
  align-items: center;
  gap: 8px;
}

.btn-danger-outline:hover {
  background: #dc3545;
  color: white;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(220, 53, 69, 0.4);
}

.btn-danger-outline svg {
  flex-shrink: 0;
}
</style>


