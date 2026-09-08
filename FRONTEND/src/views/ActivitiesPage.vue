<template>
  <div class="activities-page">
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
        <!-- ÉTAPE 1: Header avec contexte projet -->
        <div class="page-header">
          <div>
            <h1>Activités - {{ projetInfo.nom }}</h1>
            <p class="subtitle">Responsable: {{ projetInfo.responsable }}</p>
          </div>
          <div class="header-buttons">
            <button @click="openModal()" class="btn btn-primary">Nouvelle Activité</button>
          </div>
        </div>

        <!-- Budget Summary -->
        <div class="budget-summary">
          <div class="budget-card">
            <span class="budget-label">Budget Projet Total</span>
            <span class="budget-value">{{ formatCurrency(projetInfo.budget) }}</span>
          </div>
          <div class="budget-card">
            <span class="budget-label">Budget Prévu Activités</span>
            <span class="budget-value">{{ formatCurrency(budgetPrevuTotal) }}</span>
          </div>
          <div class="budget-card disponible">
            <span class="budget-label">Budget Disponible</span>
            <span class="budget-value">{{ formatCurrency(projetInfo.budget - budgetPrevuTotal) }}</span>
          </div>
        </div>

        <!-- Search and Filter Section -->
        <SearchBar
          :initialSearchQuery="searchQuery"
          :initialSelectedStatus="selectedStatus"
          @search="handleSearchAndFilter"
        />


        <!-- Loading/Error -->
        <div v-if="loading" class="loading-state">
          <div class="spinner"></div>
          <p>Chargement des activités...</p>
        </div>

        <div v-else-if="error" class="error-state">
          <p>{{ error }}</p>
        </div>

        <!-- ÉTAPE 2: Liste des activités -->
        <div v-else>
          <!-- Stats -->
          <div class="stats-row">
            <div class="stat-card">
              <span class="stat-label">Total Activités</span>
              <span class="stat-value">{{ activities.length }}</span>
            </div>
            <div class="stat-card">
              <span class="stat-label">Budget Prévu Total</span>
              <span class="stat-value">{{ formatCurrency(budgetPrevuTotal) }}</span>
            </div>
            <div class="stat-card">
              <span class="stat-label">Budget Réel Total</span>
              <span class="stat-value">{{ formatCurrency(budgetReelTotal) }}</span>
            </div>
            <div class="stat-card">
              <span class="stat-label">En Cours</span>
              <span class="stat-value">{{ activitiesEnCours }}</span>
            </div>
          </div>

          <!-- Table -->
          <div class="table-card">
            <div v-if="filteredActivities.length === 0" class="empty-state">
              <h3>Aucune activité</h3>
              <p>Commencez par créer votre première activité</p>
              <button @click="openModal()" class="btn btn-primary">Créer une activité</button>
            </div>

            <table v-else class="table">
              <thead>
                <tr>
                  <th>Nom de l'Activité</th>
                  <th>Budget Prévisionnel</th>
                  <th>Budget Réel</th>
                  <!-- <th>Taux Exécution</th> -->
                  <th>Statut</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="activite in filteredActivities" :key="activite.id_activ">
                  <td class="font-bold">{{ activite.nom_activ }}</td>
                  <td class="font-bold">{{ formatCurrency(activite.budget_previsionnel) }}</td>
                  <td>{{ formatCurrency(activite.budget_reel) }}</td>
                  <!-- <td><span class="badge badge-progress">{{ activite.taux_execution || 0 }}%</span></td> -->
                  <td><span class="badge" :class="'badge-' + getStatusClass(activite.statut_activ)">{{ activite.statut_activ }}</span></td>
                  <td>
                    <div class="action-buttons">
                      <button @click="openModal(activite)" class="btn-icon " title="Modifier">
<svg viewBox="0 0 24 24" fill="none" stroke="#0044C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z"></path></svg>
</button>
                      <button @click="confirmDelete(activite)" class="btn-icon " title="Supprimer">
<svg viewBox="0 0 24 24" fill="none" stroke="#C71616" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line></svg>
</button>
                      <button @click="goToActions(activite.id_activ)" class="btn-icon " title="Voir Dépenses">
<svg viewBox="0 0 24 24" fill="none" stroke="#C75916" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="16"></line><line x1="8" y1="12" x2="16" y2="12"></line></svg>
</button>
                      <button @click="goToDemandes(activite.id_activ)" class="btn-icon " title="Demandes Ressources">
<svg viewBox="0 0 24 24" fill="none" stroke="#5900C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>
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

    <!-- ÉTAPE 3: Formulaire Création/Modification -->
    <Modal v-if="showModal" @close="closeModal">
      <template #header>{{ editingActivite ? 'Modifier l\'Activité' : 'Nouvelle Activité' }}</template>
      <template #body>
        <form @submit.prevent="handleSubmit">
          <!-- Champs Obligatoires -->
          <div class="form-section">
            <h3 class="section-title">Informations Obligatoires</h3>

            <div class="form-group">
              <label>Nom de l'Activité *</label>
              <input v-model="form.nom_activ" type="text" required placeholder="Ex: Formation du personnel" />
            </div>

            <div class="form-group">
              <label>Budget Prévisionnel (Ar) *</label>
              <input v-model.number="form.budget_previsionnel" type="number" min="0" required placeholder="Ex: 2000000" />
            </div>
          </div>

          <!-- Champs Optionnels -->
          <div class="form-section">
            <h3 class="section-title">Informations Optionnelles</h3>

            <div class="form-group">
              <label>Description</label>
              <textarea v-model="form.desc_activ" rows="3" placeholder="Description détaillée de l'activité"></textarea>
            </div>

            <div class="form-group">
              <label>Observations</label>
              <textarea v-model="form.obser_activ" rows="2" placeholder="Remarques ou observations"></textarea>
            </div>

            <div class="form-row">
              <div class="form-group">
                <label>Date de Début</label>
                <input v-model="computedDateDebutActiv" type="text" placeholder="JJ/MM/AAAA" />
                <small class="form-text text-muted">Format: JJ/MM/AAAA</small>
              </div>

              <div class="form-group">
                <label>Date de Fin</label>
                <input v-model="computedDateFinActiv" type="text" placeholder="JJ/MM/AAAA" />
                <small class="form-text text-muted">Format: JJ/MM/AAAA</small>
              </div>
            </div>

            <div class="form-group">
              <label>Statut</label>
              <select v-model="form.statut_activ">
                <option value="">-- Choisir --</option>
                <option value="Nouveau">Nouveau</option>
                <option value="A venir">A venir</option>
                <option value="EN_COURS">En cours</option>
                <option value="Fermé">Fermé</option>
              </select>
            </div>
          </div>

          <div v-if="modalError" class="error-message">{{ modalError }}</div>

          <div class="modal-footer">
            <button type="button" @click="closeModal" class="btn btn-secondary">Annuler</button>
            <button type="submit" class="btn btn-primary" :disabled="submitting">
              {{ submitting ? 'Enregistrement...' : (editingActivite ? 'Modifier' : 'Créer') }}
            </button>
          </div>
        </form>
      </template>
    </Modal>

    <!-- Delete Confirmation -->
    <ConfirmModal
      v-if="showDeleteModal"
      title="Supprimer l\'Activité"
      :message="`Êtes-vous sûr de vouloir supprimer '${activiteToDelete?.nom_activ}' ?`"
      confirmText="Supprimer"
      @confirm="handleDelete"
      @cancel="showDeleteModal = false"
      :loading="submitting"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, onActivated } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useNavigationStore } from '@/stores/navigation'
import { activitiesAPI } from '@/api/activities'
import { projectsAPI } from '@/api/projects'
import Breadcrumb from '@/components/Breadcrumb.vue'
import Modal from '@/components/Modal.vue'
import ConfirmModal from '@/components/ConfirmModal.vue'
import SearchBar from '@/components/SearchBar.vue'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const navigationStore = useNavigationStore()

const projetId = ref(route.params.projetId)
const projetInfo = ref({ nom: '', responsable: '', budget: 0 })
const activities = ref([])
const loading = ref(true)
const error = ref(null)

// Filtering and Search
const searchQuery = ref('')
const selectedStatus = ref('')

const showModal = ref(false)
const showDeleteModal = ref(false)
const editingActivite = ref(null)
const activiteToDelete = ref(null)
const submitting = ref(false)
const modalError = ref(null)

const form = ref({
  nom_activ: '',
  budget_previsionnel: null,
  desc_activ: '',
  obser_activ: '',
  date_debut_activ: '',
  date_fin_activ: '',
  statut_activ: ''
})

// Computed
const budgetPrevuTotal = computed(() => {
  return activities.value.reduce((sum, a) => sum + (a.budget_previsionnel || 0), 0)
})

const budgetReelTotal = computed(() => {
  return activities.value.reduce((sum, a) => sum + (a.budget_reel || 0), 0)
})

const activitiesEnCours = computed(() => {
  return activities.value.filter(a => a.statut_activ === 'EN_COURS').length
})

// Multi-criteria filtering for activities
// Automatically filters the activities list based on search query and status
const filteredActivities = computed(() => {
  let filtered = activities.value

  // Search by activity name (Case-insensitive)
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    filtered = filtered.filter(activite =>
      (activite.nom_activ && activite.nom_activ.toLowerCase().includes(query)) ||
      (activite.nom && activite.nom.toLowerCase().includes(query)) // Fallback if API returns 'nom'
    )
  }

  // Filter by status (Case-sensitive match with API value)
  if (selectedStatus.value) {
    filtered = filtered.filter(activite => activite.statut_activ === selectedStatus.value)
  }

  return filtered
})

const computedDateDebutActiv = computed({
  get: () => {
    if (!form.value.date_debut_activ) return '';
    const [year, month, day] = form.value.date_debut_activ.split('-');
    return `${day}/${month}/${year}`;
  },
  set: (value) => {
    if (!value) {
      form.value.date_debut_activ = '';
      return;
    }
    const parts = value.split('/');
    if (parts.length === 3) {
      const [day, month, year] = parts;
      if (day.length === 2 && month.length === 2 && year.length === 4 &&
          !isNaN(day) && !isNaN(month) && !isNaN(year) &&
          parseInt(month) >= 1 && parseInt(month) <= 12 &&
          parseInt(day) >= 1 && parseInt(day) <= 31) {
        form.value.date_debut_activ = `${year}-${month}-${day}`;
      } else {
        console.error("Invalid date format entered for date_debut_activ:", value);
      }
    } else {
       console.error("Invalid date format entered for date_debut_activ:", value);
    }
  }
});

const computedDateFinActiv = computed({
  get: () => {
    if (!form.value.date_fin_activ) return '';
    const [year, month, day] = form.value.date_fin_activ.split('-');
    return `${day}/${month}/${year}`;
  },
  set: (value) => {
    if (!value) {
      form.value.date_fin_activ = '';
      return;
    }
    const parts = value.split('/');
    if (parts.length === 3) {
      const [day, month, year] = parts;
      if (day.length === 2 && month.length === 2 && year.length === 4 &&
          !isNaN(day) && !isNaN(month) && !isNaN(year) &&
          parseInt(month) >= 1 && parseInt(month) <= 12 &&
          parseInt(day) >= 1 && parseInt(day) <= 31) {
        form.value.date_fin_activ = `${year}-${month}-${day}`;
      } else {
        console.error("Invalid date format entered for date_fin_activ:", value);
      }
    } else {
       console.error("Invalid date format entered for date_fin_activ:", value);
    }
  }
});

onMounted(async () => {
  await Promise.all([loadProjetInfo(), loadActivities()])
})

// Watch route params to reload when navigating back
watch(() => route.params.projetId, async (newId) => {
  if (newId) {
    projetId.value = newId
    await Promise.all([loadProjetInfo(), loadActivities()])
  }
})

async function loadProjetInfo() {
  try {
    const response = await projectsAPI.getProject(projetId.value)
    projetInfo.value = {
      nom: response.data.nom || response.data.nom_pro || '',
      responsable: response.data.responsable || response.data.responsable_nom || '',
      budget: response.data.budget || response.data.montant_budget || 0
    }
    // Set project name in navigation store for breadcrumb
    navigationStore.setProjet(projetInfo.value.nom)
  } catch (err) {
    console.error('Erreur chargement projet:', err)
  }
}

async function loadActivities() {
  loading.value = true
  error.value = null
  try {
    const response = await activitiesAPI.getAllActivities(projetId.value)
    activities.value = response.data || []
  } catch (err) {
    error.value = err.response?.data?.msg || 'Erreur de chargement'
  } finally {
    loading.value = false
  }
}

// Handler for SearchBar's emitted search event
// Handler for SearchBar's emitted search event
// This function updates the filter refs, which triggers the 'filteredActivities' computed property.
function handleSearchAndFilter({ query, status }) {
  searchQuery.value = query;
  selectedStatus.value = status;
}



function openModal(activite = null) {
  editingActivite.value = activite
  if (activite) {
    form.value = {
      nom_activ: activite.nom_activ || '',
      budget_previsionnel: activite.budget_previsionnel || 0,
      desc_activ: activite.desc_activ || '',
      obser_activ: activite.obser_activ || '',
      date_debut_activ: activite.date_debut_activ || '',
      date_fin_activ: activite.date_fin_activ || '',
      statut_activ: activite.statut_activ || ''
    }
  } else {
    form.value = {
      nom_activ: '',
      budget_previsionnel: null,
      desc_activ: '',
      obser_activ: '',
      date_debut_activ: '',
      date_fin_activ: '',
      statut_activ: ''
    }
  }
  modalError.value = null
  showModal.value = true
}

function closeModal() {
  showModal.value = false
  editingActivite.value = null
  modalError.value = null
}

function confirmDelete(activite) {
  activiteToDelete.value = activite
  showDeleteModal.value = true
}

async function handleSubmit() {
  submitting.value = true
  modalError.value = null
  const payload = { ...form.value }
  try {
    let response;
    if (editingActivite.value) {
      response = await activitiesAPI.updateActivity(editingActivite.value.id_activ || editingActivite.value.id, payload)
    } else {
      response = await activitiesAPI.createActivity(projetId.value, payload)
    }
    console.log(`API ${editingActivite.value ? 'Update' : 'Create'} Status: ${response.status}`); // Added log
    await loadActivities()
    closeModal()
  } catch (err) {
    modalError.value = err.response?.data?.error || err.response?.data?.msg || 'Erreur'
    console.error(`API Error: ${err.response?.status} - ${err.response?.data?.msg || err.message}`); // Added error log
  } finally {
    submitting.value = false
  }
}

async function handleDelete() {
  submitting.value = true
  try {
    const response = await activitiesAPI.deleteActivity(activiteToDelete.value.id_activ || activiteToDelete.value.id)
    console.log(`API Delete Status: ${response.status}`); // Added log
    await loadActivities()
    showDeleteModal.value = false
  } catch (err) {
    modalError.value = err.response?.data?.msg || 'Erreur de suppression'
    console.error(`API Error: ${err.response?.status} - ${err.response?.data?.msg || err.message}`); // Added error log
  } finally {
    submitting.value = false
  }
}

function goToActions(activiteId) {
  router.push(`/activities/${projetId.value}/actions/${activiteId}`)
}

function goToDemandes(activiteId) {
  router.push(`/activities/${projetId.value}/demandes/${activiteId}`)
}

function formatCurrency(value) {
  if (!value) return '0 Ar'
  const absoluteValue = Math.abs(value)
  return new Intl.NumberFormat('fr-MG', {
    style: 'currency',
    currency: 'MGA',
    minimumFractionDigits: 0
  }).format(absoluteValue).replace('MGA', 'Ar')
}

function getStatusClass(statut) {
  const map = {
    'Nouveau': 'default',
    'A venir': 'warning',
    'EN_COURS': 'progress',
    'Fermé': 'success'
  }
  return map[statut] || 'default'
}

function formatDateLong(dateString) {
  if (!dateString) return '-';
  const options = { day: '2-digit', month: '2-digit', year: 'numeric' };
  const date = new Date(dateString + 'T00:00:00'); // Assuming dateString is YYYY-MM-DD
  return new Intl.DateTimeFormat('fr-FR', options).format(date);
}
</script>

<style scoped>
.activities-page {
  min-height: 100vh;
  background: #f5f7fa;
}

/*Navbar */
.navbar {
  background: #fff;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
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
}

.app-name {
  color: #1e3c72;
  font-size: 24px;
  font-weight: 700;
}

.breadcrumb-wrapper {
  flex: 1;
  display: flex;
  justify-content: center;
}

/* .nav-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #1e3c72;
  font-size: 14px;
  font-weight: 500;
}

.role-badge {
  background: #1e3c72;
  color: white;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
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

/* Main */
.main-content {
  padding: 30px 20px;
}

.container {
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  background: white;
  padding: 30px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(30,60,114,0.1);
}

.page-header h1 {
  margin: 0 0 8px 0;
  color: #1e3c72;
  font-size: 32px;
}

.subtitle {
  margin: 0;
  color: #666;
  font-size: 16px;
}

.header-buttons {
  display: flex;
  gap: 12px;
}

/* Budget Summary */
.budget-summary {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 30px;
}

.budget-card {
  background: white;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(30,60,114,0.1);
  display: flex;
  flex-direction: column;
  gap: 8px;
  border-left: 4px solid #1e3c72;
}

.budget-card.disponible {
  border-left-color: #28a745;
  background: linear-gradient(135deg, #e8f5e9 0%, #fff 100%);
}

.budget-label {
  color: #666;
  font-size: 14px;
}

.budget-value {
  color: #1e3c72;
  font-size: 24px;
  font-weight: 700;
}

/* Stats */
.stats-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  background: white;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(30,60,114,0.1);
  display: flex;
  flex-direction: column;
  gap: 8px;
  border-left: 4px solid #1e3c72;
}

.stat-label {
  color: #666;
  font-size: 14px;
}

.stat-value {
  color: #1e3c72;
  font-size: 28px;
  font-weight: 700;
}

/* Table */
.table-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(30,60,114,0.1);
  overflow: hidden;
}

.table {
  width: 100%;
  border-collapse: collapse;
}

.table th {
  text-align: left;
  padding: 16px;
  background: #f8f9fa;
  color: #666;
  font-weight: 600;
  font-size: 14px;
  text-transform: uppercase;
  border-bottom: 2px solid #dee2e6;
}

.table td {
  padding: 16px;
  border-bottom: 1px solid #e9ecef;
}

.table tbody tr:hover {
  background: #f8f9fa;
}

.font-bold {
  font-weight: 600;
  color: #1e3c72;
}

/* Badges */
.badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
}

.badge-progress {
  background: #e3f2fd;
  color: #1e3c72;
}

.badge-success {
  background: #e8f5e9;
  color: #388e3c;
}

.badge-warning {
  background: #fff3e0;
  color: #f57c00;
}

.badge-danger {
  background: #ffebee;
  color: #d32f2f;
}

.badge-default {
  background: #f5f5f5;
  color: #757575;
}

/* Action Buttons */
.action-buttons {
  display: flex;
  gap: 8px;
  justify-content: center;
}












/* Buttons */
.btn {
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  display: flex;
  align-items: center;
  gap: 8px;
}

.btn-primary {
  background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
  color: white;
  box-shadow: 0 4px 12px rgba(30,60,114,0.3);
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(30,60,114,0.4);
}

.btn-secondary {
  background: #6c757d;
  color: white;
}

.btn-secondary:hover {
  background: #5a6268;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Forms */
.form-section {
  margin-bottom: 24px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.section-title {
  color: #1e3c72;
  font-size: 18px;
  font-weight: 700;
  margin: 0 0 16px 0;
  padding-bottom: 8px;
  border-bottom: 2px solid #1e3c72;
}

.form-group {
  margin-bottom: 16px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.form-row .form-group {
  margin-bottom: 0;
}

label {
  display: block;
  margin-bottom: 6px;
  color: #444;
  font-weight: 500;
  font-size: 14px;
}

input, textarea, select {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  font-family: inherit;
  box-sizing: border-box;
}

input:focus, textarea:focus, select:focus {
  outline: none;
  border-color: #1e3c72;
  box-shadow: 0 0 0 3px rgba(30,60,114,0.1);
}

.error-message {
  background: #fee;
  color: #c33;
  padding: 12px;
  border-radius: 6px;
  margin: 16px 0;
  text-align: center;
}

.modal-footer {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid #e9ecef;
}

/* Loading & Error */
.loading-state, .error-state {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 12px;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #1e3c72;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 20px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Empty State */
.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.empty-state h3 {
  margin: 0 0 8px 0;
  color: #333;
}

.empty-state p {
  color: #666;
  margin: 0 0 24px 0;
}

/* Responsive */
@media (max-width: 768px) {
  .page-header, .header-buttons {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  .budget-summary {
    grid-template-columns: 1fr;
  }
}
</style>


