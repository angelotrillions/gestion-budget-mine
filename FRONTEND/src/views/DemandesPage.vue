<template>
  <div class="demandes-page">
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
            <h1>Demandes de Ressources - {{ activiteNom }}</h1>
            <p class="subtitle">Workflow de validation des ressources</p>
          </div>
          <div class="header-buttons">
            <button @click="openModal()" class="btn btn-primary">Nouvelle Demande</button>
          </div>
        </div>

        <!-- Stats -->
        <div class="stats-row">
          <div class="stat-mini stat-info">
            <span class="stat-label">Total Demandes</span>
            <span class="stat-value">{{ demandes.length }}</span>
          </div>
          <div class="stat-mini stat-warning">
            <span class="stat-label">En Attente</span>
            <span class="stat-value">{{ pendingCount }}</span>
          </div>
          <div class="stat-mini stat-success">
            <span class="stat-label">Approuvées</span>
            <span class="stat-value">{{ approvedCount }}</span>
          </div>
          <div class="stat-mini stat-danger">
            <span class="stat-label">Rejetées</span>
            <span class="stat-value">{{ rejectedCount }}</span>
          </div>
        </div>

        <!-- Barre de Recherche et Filtres -->
        <div class="search-section">
          <div class="search-container">
            <input 
              v-model="searchQuery"
              placeholder="Rechercher par désignation..."
              class="search-input"
            />
            <button class="search-btn">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
                <circle cx="11" cy="11" r="8"></circle>
                <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
              </svg>
            </button>
          </div>
          
          <div class="filter-options">
            <select v-model="selectedStatus" class="filter-select">
              <option value="">Tous les statuts</option>
              <option value="PENDING">En attente</option>
              <option value="APPROVED">Approuvée</option>
              <option value="REJECTED">Rejetée</option>
            </select>
          </div>
        </div>

        <!-- Loading -->
        <div v-if="loading" class="loading-state">
          <div class="spinner"></div>
          <p>Chargement des demandes...</p>
        </div>

        <!-- Error -->
        <div v-else-if="error" class="error-state">
          <p>{{ error }}</p>
        </div>

        <!-- Demandes List -->
        <div v-else class="table-card">
          <div v-if="filteredDemandes.length === 0" class="empty-state">
            <h3>Aucune demande trouvée</h3>
            <p v-if="demandes.length > 0">Ajustez votre recherche ou vos filtres.</p>
            <p v-else>Créez votre première demande de ressource.</p>
            <button v-if="demandes.length === 0" @click="openModal()" class="btn btn-primary">Créer une demande</button>
          </div>

          <table v-else class="table">
            <thead>
              <tr>
                <th>Ressource Demandée</th>
                <th>Quantité Prévue</th>
                <th>Prix Total Prévu</th>
                <th>Statut</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="demande in filteredDemandes" :key="`${demande.id}-${demande.statut}`">
                <td class="font-bold">{{ demande.designation }}</td>
                <td>{{ demande.quant_prev }}</td>
                <td>{{ formatCurrency(demande.prix_total_prev) }}</td>
                <td>
                  <span class="badge" :class="getStatusClass(demande.statut)">
                    {{ demande.statut === 'PENDING' ? 'En attente' : (demande.statut === 'APPROVED' ? 'Approuvée' : 'Rejetée') }}
                  </span>
                </td>
                <td>
                  <div class="action-buttons-wrapper">
                    <div v-if="demande.statut === 'PENDING'" class="workflow-buttons">
                      <button @click="confirmApprove(demande)" class="btn-workflow btn-approve">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                          <polyline points="20 6 9 17 4 12"></polyline>
                        </svg>
                        <span>Approuver</span>
                      </button>
                      <button @click="confirmReject(demande)" class="btn-workflow btn-reject">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                          <line x1="18" y1="6" x2="6" y2="18"></line>
                          <line x1="6" y1="6" x2="18" y2="18"></line>
                        </svg>
                        <span>Rejeter</span>
                      </button>
                    </div>
                    <div class="action-buttons">
                      <button @click="openEditModal(demande)" class="btn-icon " title="Modifier">
<svg viewBox="0 0 24 24" fill="none" stroke="#0044C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z"></path></svg>
</button>
                      <button @click="confirmDelete(demande)" class="btn-icon " title="Supprimer">
<svg viewBox="0 0 24 24" fill="none" stroke="#C71616" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line></svg>
</button>
                      <button @click="viewDetails(demande)" class="btn-icon " title="Détails">
<svg viewBox="0 0 24 24" fill="none" stroke="#5900C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>
</button>
                    </div>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </main>

    <!-- Modals (Create/Edit, Confirmations, Details) -->
    <Modal v-if="showModal" @close="closeModal">
      <template #header>{{ isEditMode ? 'Modifier la Demande' : 'Nouvelle Demande de Ressource' }}</template>
      <template #body>
        <form @submit.prevent="handleSubmit">
          <div class="form-section">
            <h3 class="section-title">Informations de la Demande</h3>
            <div class="form-group">
              <label>Désignation *</label>
              <input v-model="form.designation" type="text" required placeholder="Ex: Ordinateurs Portables HP EliteBook,..."/>
            </div>
            <div class="form-group">
              <label>Type Ressource *</label>
              <input v-model="form.type_ressource" type="text" required placeholder="Matériel Informatique, Mobilier, Service..."/>
            </div>
            <div class="form-row">
              <div class="form-group">
                <label>Quantité Demandée *</label>
                <input v-model.number="form.quant_prev" type="number" min="1" required placeholder="Ex: 5" />
              </div>
              <div class="form-group">
                <label>Prix Unitaire Prévu (Ar)</label>
                <input v-model.number="form.prix_unitaire_prev" type="number" min="0" placeholder="Ex: 50000" />
              </div>
            </div>
            <div class="form-group">
              <label>Prix Total Prévu</label>
              <input :value="formatCurrency(prixTotalPrev)" type="text" disabled class="calculated-field" />
            </div>
            <div class="form-group">
              <label>Justification du Besoin *</label>
              <textarea v-model="form.justification" rows="3" required placeholder="Expliquez pourquoi cette ressource est nécessaire..."></textarea>
            </div>
            <div class="form-group activite-info">
              <label>Activité Liée</label>
              <input type="text" :value="activiteNom" disabled class="disabled-field"/>
              <input type="hidden" name="id_activ" :value="activiteId" />
              <small class="field-hint">Cette demande sera liée à l'activité ci-dessus</small>
            </div>
          </div>
          <div v-if="modalError" class="error-message">{{ modalError }}</div>
          <div class="modal-footer">
            <button type="button" @click="closeModal" class="btn btn-secondary">Annuler</button>
            <button type="submit" class="btn btn-primary" :disabled="submitting">
              {{ submitting ? 'Envoi...' : 'Soumettre la Demande' }}
            </button>
          </div>
        </form>
      </template>
    </Modal>

    <ConfirmModal v-if="showApproveModal" title="Approuver la Demande" :message="`Voulez-vous approuver la demande de '${demandeToProcess?.designation}' pour ${formatCurrency(demandeToProcess?.prix_total_prev)} ?`" confirmText="Approuver" @confirm="handleApprove" @cancel="showApproveModal = false" :loading="submitting"/>
    <ConfirmModal v-if="showRejectModal" title="Rejeter la Demande" :message="`Voulez-vous rejeter la demande de '${demandeToProcess?.designation}' ?`" confirmText="Rejeter" @confirm="handleReject" @cancel="showRejectModal = false" :loading="submitting"/>
    <ConfirmModal v-if="showDeleteModal" title="Supprimer la Demande" :message="`Voulez-vous vraiment supprimer la demande de '${demandeToDelete?.designation}' ? Cette action est irréversible.`" confirmText="Supprimer" @confirm="handleDelete" @cancel="showDeleteModal = false" :loading="submitting"/>

    <Modal v-if="showDetailsModal" @close="showDetailsModal = false">
      <template #header>Détails de la Demande</template>
      <template #body>
        <div class="details-content" v-if="selectedDemande">
          <div class="detail-row"><span class="detail-label">Désignation:</span><span class="detail-value">{{ selectedDemande.designation }}</span></div>
          <div class="detail-row"><span class="detail-label">Quantité Prévue:</span><span class="detail-value">{{ selectedDemande.quant_prev }}</span></div>
          <div class="detail-row"><span class="detail-label">Prix Total Prévu:</span><span class="detail-value">{{ formatCurrency(selectedDemande.prix_total_prev) }}</span></div>
          <div class="detail-row"><span class="detail-label">Statut:</span><span class="badge" :class="getStatusClass(selectedDemande.statut)">{{ selectedDemande.statut }}</span></div>
          <div class="detail-row" v-if="selectedDemande.justification"><span class="detail-label">Justification:</span><span class="detail-value">{{ selectedDemande.justification }}</span></div>
        </div>
        <div class="modal-footer">
          <button @click="showDetailsModal = false" class="btn btn-secondary">Fermer</button>
        </div>
      </template>
    </Modal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useNavigationStore } from '@/stores/navigation'
import { demandesAPI } from '@/api/demandes'
import { ressourcesAPI } from '@/api/ressources'
import { activitiesAPI } from '@/api/activities'
import { projectsAPI } from '@/api/projects'
import Breadcrumb from '@/components/Breadcrumb.vue'
import Modal from '@/components/Modal.vue'
import ConfirmModal from '@/components/ConfirmModal.vue'

const route = useRoute()
const authStore = useAuthStore()
const navigationStore = useNavigationStore()

const activiteId = ref(parseInt(route.params.activiteId))
const projetId = ref(parseInt(route.params.projetId))
const activiteNom = ref('Chargement...')
const projetNom = ref('')

const demandes = ref([])
const ressources = ref([])
const loading = ref(true)
const error = ref(null)

const showModal = ref(false)
const showApproveModal = ref(false)
const showRejectModal = ref(false)
const showDeleteModal = ref(false)
const showDetailsModal = ref(false)
const demandeToProcess = ref(null)
const demandeToDelete = ref(null)
const selectedDemande = ref(null)
const editingDemande = ref(null)
const isEditMode = ref(false)
const submitting = ref(false)
const modalError = ref(null)

// Search and Filter refs
const searchQuery = ref('')
const selectedStatus = ref('')

const form = ref({
  id_ress: '',
  designation: '',
  type_ressource: '',
  quant_prev: null,
  prix_unitaire_prev: null,
  justification: ''
})

// Computed properties
const prixTotalPrev = computed(() => {
  const q = form.value.quant_prev || 0
  const p = form.value.prix_unitaire_prev || 0
  return q * p
})

const pendingCount = computed(() => demandes.value.filter(d => d.statut === 'PENDING').length)
const approvedCount = computed(() => demandes.value.filter(d => d.statut === 'APPROVED').length)
const rejectedCount = computed(() => demandes.value.filter(d => d.statut === 'REJECTED').length)

const filteredDemandes = computed(() => {
  let filtered = demandes.value

  // Filter by search query
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    filtered = filtered.filter(demande => 
      demande.designation.toLowerCase().includes(query)
    )
  }

  // Filter by status
  if (selectedStatus.value) {
    filtered = filtered.filter(demande => demande.statut === selectedStatus.value)
  }

  return filtered
})


// Lifecycle
onMounted(async () => {
  await Promise.all([
    loadProjetInfo(),
    loadActiviteInfo(),
    loadDemandes(),
    loadRessources()
  ])
})

// Methods
async function loadProjetInfo() {
  try {
    const response = await projectsAPI.getProject(projetId.value)
    projetNom.value = response.data.nom || response.data.nom_pro || 'Projet'
    navigationStore.setProjet(projetNom.value)
  } catch (err) {
    console.error('Erreur chargement projet:', err)
  }
}

async function loadActiviteInfo() {
  try {
    const response = await activitiesAPI.getActivity(activiteId.value)
    activiteNom.value = response.data.nom || 'Activité'
    navigationStore.setActivite(activiteNom.value)
  } catch (err) {
    console.error('Erreur chargement activité:', err)
  }
}

async function loadDemandes() {
  loading.value = true
  error.value = null
  try {
    const response = await demandesAPI.getDemandes(activiteId.value)
    demandes.value = [...(response.data || [])]
  } catch (err) {
    error.value = err.response?.data?.msg || 'Erreur de chargement'
  } finally {
    loading.value = false
  }
}

async function loadRessources() {
  try {
    const response = await ressourcesAPI.getAllRessources()
    ressources.value = response.data || []
  } catch (err) {
    console.error('Erreur chargement ressources:', err)
  }
}

function openModal() {
  isEditMode.value = false
  editingDemande.value = null
  form.value = {
    id_ress: '',
    designation: '',
    type_ressource: '',
    quant_prev: null,
    prix_unitaire_prev: null,
    justification: ''
  }
  modalError.value = null
  showModal.value = true
}

function openEditModal(demande) {
  isEditMode.value = true
  editingDemande.value = demande
  form.value = {
    id_ress: demande.id_ress || '',
    designation: demande.designation || '',
    type_ressource: demande.type_ressource || '',
    quant_prev: demande.quant_prev || null,
    prix_unitaire_prev: demande.prix_unitaire_prev || null,
    justification: demande.justification || ''
  }
  modalError.value = null
  showModal.value = true
}

function closeModal() {
  showModal.value = false
  modalError.value = null
  isEditMode.value = false
  editingDemande.value = null
}

async function handleSubmit() {
  submitting.value = true
  modalError.value = null

  try {
    const payload = {
      designation: form.value.designation,
      type_ressource: form.value.type_ressource || 'MATERIELLE',
      quant_prev: form.value.quant_prev,
      prix_unitaire_prev: form.value.prix_unitaire_prev || 0,
      justification: form.value.justification,
      id_ress: form.value.id_ress || null
    }

    if (isEditMode.value && editingDemande.value) {
      await demandesAPI.updateDemande(editingDemande.value.id, payload)
    } else {
      await demandesAPI.createDemande(activiteId.value, payload)
    }

    await loadDemandes()
    closeModal()
  } catch (err) {
    modalError.value = err.response?.data?.msg || (isEditMode.value ? 'Erreur lors de la modification' : 'Erreur lors de la création')
  } finally {
    submitting.value = false
  }
}

function confirmApprove(demande) {
  demandeToProcess.value = demande
  showApproveModal.value = true
}

function confirmReject(demande) {
  demandeToProcess.value = demande
  showRejectModal.value = true
}

async function handleApprove() {
  submitting.value = true
  try {
    await demandesAPI.approveDemande(demandeToProcess.value.id)
    await loadDemandes()
    showApproveModal.value = false
  } catch (err) {
    alert(err.response?.data?.msg || 'Erreur lors de l\'approbation')
  } finally {
    submitting.value = false
  }
}

async function handleReject() {
  submitting.value = true
  try {
    await demandesAPI.rejectDemande(demandeToProcess.value.id)
    await loadDemandes()
    showRejectModal.value = false
  } catch (err) {
    alert(err.response?.data?.msg || 'Erreur lors du rejet')
  } finally {
    submitting.value = false
  }
}

function confirmDelete(demande) {
  demandeToDelete.value = demande
  showDeleteModal.value = true
}

async function handleDelete() {
  submitting.value = true
  try {
    await demandesAPI.deleteDemande(demandeToDelete.value.id)
    await loadDemandes()
    showDeleteModal.value = false
    demandeToDelete.value = null
  } catch (err) {
    alert(err.response?.data?.msg || 'Erreur lors de la suppression')
  } finally {
    submitting.value = false
  }
}

function viewDetails(demande) {
  selectedDemande.value = demande
  showDetailsModal.value = true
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
    'PENDING': 'badge-warning',
    'APPROVED': 'badge-success',
    'REJECTED': 'badge-danger'
  }
  return map[statut] || 'badge-default'
}
</script>

<style scoped>
.demandes-page {
  min-height: 100vh;
  background: #f5f7fa;
}

/*Navbar*/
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
  position: relative;
  left: 100px;
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 16px;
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
  transform: translateY(-1px);
  border-color: #1e3c72;
  box-shadow: 0 2px 8px rgba(30, 60, 114, 0.15);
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
}

.user-role {
  background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
  color: white;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
}

/* Main Content */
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
  font-size: 28px;
}

.subtitle {
  margin: 0;
  color: #666;
  font-size: 14px;
}

.header-buttons .btn-primary {
  box-shadow: 0 4px 12px rgba(30,60,114,0.3);
}

/* Stats */
.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 30px;
}

.stat-mini {
  background: white;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.stat-mini.stat-info { border-left: 4px solid #3b82f6; }
.stat-mini.stat-warning { border-left: 4px solid #f59e0b; }
.stat-mini.stat-success { border-left: 4px solid #10b981; }
.stat-mini.stat-danger { border-left: 4px solid #ef4444; }

.stat-label {
  font-size: 13px;
  color: #64748b;
  font-weight: 600;
  text-transform: uppercase;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #1e293b;
}

/* Search and Filter Section */
.search-section {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
  margin-bottom: 30px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 15px;
}

.search-container {
  display: flex;
  flex: 1;
  min-width: 300px;
}

.search-input {
  flex: 1;
  padding: 12px 16px;
  border: 2px solid #dee2e6;
  border-radius: 8px 0 0 8px;
  font-size: 14px;
  transition: all 0.3s;
}
.search-input:focus {
  outline: none;
  border-color: #1e3c72;
  box-shadow: 0 0 0 3px rgba(30, 60, 114, 0.1);
}

.search-btn {
  padding: 12px 24px;
  background: #1e3c72;
  color: white;
  border: none;
  border-radius: 0 8px 8px 0;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.3s;
}
.search-btn:hover {
  background: #2a5298;
}

.filter-options {
  display: flex;
  gap: 10px;
  align-items: center;
}

.filter-select {
  padding: 12px 16px;
  border: 2px solid #dee2e6;
  border-radius: 8px;
  font-size: 14px;
  background: white;
  cursor: pointer;
  min-width: 180px;
}
.filter-select:focus {
  outline: none;
  border-color: #1e3c72;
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
  vertical-align: middle;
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
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.badge-warning { background: #fffbeb; color: #b45309; }
.badge-success { background: #f0fdf4; color: #15803d; }
.badge-danger { background: #fef2f2; color: #b91c1c; }
.badge-default { background: #f5f5f5; color: #757575; }

/* Action Buttons */
.action-buttons-wrapper {
  display: flex;
  flex-direction: column;
  gap: 8px;
  align-items: center;
}

.workflow-buttons {
  display: flex;
  gap: 6px;
  margin-bottom: 4px;
}

.btn-workflow {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border: none;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  color: white;
}
.btn-approve { background: #10b981; box-shadow: 0 3px 10px rgba(16, 185, 129, 0.3); }
.btn-approve:hover { background: #059669; transform: translateY(-1px); }
.btn-reject { background: #ef4444; box-shadow: 0 3px 10px rgba(239, 68, 68, 0.3); }
.btn-reject:hover { background: #dc2626; transform: translateY(-1px); }

.action-buttons {
  display: flex;
  gap: 8px;
}




.btn-blue svg { color: #3b82f6; }
.btn-orange svg { color: #f59e0b; }
.btn-danger svg { color: #4b5563; }

/* General Buttons */
.btn {
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}
.btn-primary { background: #1e3c72; color: white; }
.btn-primary:hover:not(:disabled) { background: #2a5298; transform: translateY(-2px); }
.btn-secondary { background: #6c757d; color: white; }
.btn:disabled { opacity: 0.6; cursor: not-allowed; }

/* Forms & Modal */
.form-section { margin-bottom: 24px; padding: 20px; background: #f8f9fa; border-radius: 12px; }
.section-title { color: #1e3c72; font-size: 18px; margin: 0 0 16px 0; padding-bottom: 8px; border-bottom: 1px solid #dee2e6; }
.form-group { margin-bottom: 16px; }
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
label { display: block; margin-bottom: 6px; color: #444; font-weight: 500; font-size: 14px; }
input, textarea { width: 100%; padding: 12px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px; }
input:focus, textarea:focus { outline: none; border-color: #1e3c72; box-shadow: 0 0 0 3px rgba(30,60,114,0.1); }
input:disabled { background: #e9ecef; }
.calculated-field, .disabled-field { background: #e9ecef; font-weight: 600; color: #1e3c72; cursor: not-allowed; }
.activite-info { background: #eef2ff; padding: 16px; border-radius: 8px; border-left: 4px solid #4f46e5; }
.field-hint { font-size: 12px; color: #666; }
.error-message { background: #fee; color: #c33; padding: 12px; border-radius: 6px; margin: 16px 0; }
.modal-footer { display: flex; gap: 12px; justify-content: flex-end; margin-top: 24px; padding-top: 24px; border-top: 1px solid #e9ecef; }

/* Details Modal */
.details-content { padding: 20px 0; }
.detail-row { display: flex; padding: 12px 0; border-bottom: 1px solid #e9ecef; }
.detail-label { font-weight: 600; color: #666; width: 150px; flex-shrink: 0; }
.detail-value { color: #1e293b; }

/* Loading & States */
.loading-state, .error-state, .empty-state { text-align: center; padding: 60px 20px; background: white; border-radius: 12px; }
.spinner { width: 50px; height: 50px; border: 4px solid #f3f3f3; border-top: 4px solid #1e3c72; border-radius: 50%; animation: spin 1s linear infinite; margin: 0 auto 20px; }
@keyframes spin { to { transform: rotate(360deg); } }

/* Responsive */
@media (max-width: 768px) {
  .stats-row { grid-template-columns: 1fr 1fr; }
  .form-row { grid-template-columns: 1fr; }
  .search-section { flex-direction: column; align-items: stretch; }
}
</style>


