<template>
  <div class="projects-page">
    <!--Navbar -->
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
            <h1>Gestion des Projets</h1>
            <p class="subtitle">Créer et gérer vos projets budgétaires</p>
          </div>
          <div class="header-buttons">
            <button v-if="selectedCount > 0" @click="confirmBulkDelete" class="btn btn-danger-outline">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
                <polyline points="3 6 5 6 21 6"></polyline>
                <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
              </svg>
              Supprimer ({{ selectedCount }})
            </button>
            <button @click="openModal()" class="btn btn-primary">Nouveau Projet</button>
          </div>
        </div>

        <!-- Loading State -->
        <div v-if="loading" class="loading-state">
          <div class="spinner"></div>
          <p>Chargement des projets...</p>
        </div>

        <!-- Error State -->
        <div v-else-if="error" class="error-state">
          <p>{{ error }}</p>
          <button @click="loadProjects" class="btn btn-primary">Réessayer</button>
        </div>

        <!-- Projects List -->
        <div v-else>
          <!-- Stats Cards -->
          <div class="stats-row">
            <div class="stat-card">
              <span class="stat-label">Total Projets</span>
              <span class="stat-value">{{ stats.total_projects }}</span>
            </div>
            <div class="stat-card">
              <span class="stat-label">Budget Total</span>
              <span class="stat-value">{{ formatCurrency(stats.total_budget) }}</span>
            </div>
            <div class="stat-card">
              <span class="stat-label">En Cours</span>
              <span class="stat-value">{{ stats.projects_en_cours }}</span>
            </div>
          </div>

          <!-- Barre de Recherche -->
          <div class="search-section">
            <div class="search-container">
              <input 
                v-model="searchQuery"
                @input="onSearch"
                placeholder="Rechercher par numéro ou nom de projet..."
                class="search-input"
              />
              <button @click="loadProjects" class="search-btn">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
                  <circle cx="11" cy="11" r="8"></circle>
                  <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
                </svg>
              </button>
            </div>
            
            <div class="filter-options">
              <select v-model="selectedType" @change="loadProjects" class="filter-select">
                <option value="">Tous types</option>
                <option value="Interne">Interne</option>
                <option value="Financement">Financement</option>
              </select>
              
              <select v-model="selectedStatus" @change="loadProjects" class="filter-select">
                <option value="">Tous statuts</option>
                <option value="Nouveau">Nouveau</option>
                <option value="EN_COURS">En Cours</option>
                <option value="EN_ATTENTE">En Attente</option>
                <option value="SUSPENDUE">Suspendu</option>
                <option value="TERMINE">Terminé</option>
                <option value="ANNULE">Annulé</option>
              </select>
            </div>
          </div>

          <!-- Projects Table -->
          <div class="table-card">
            <div v-if="filteredProjects.length === 0" class="empty-state">
              <h3>Aucun projet</h3>
              <p>Commencez par créer votre premier projet</p>
              <button @click="openModal()" class="btn btn-primary">Créer un projet</button>
            </div>

            <table v-else class="table">
              <thead>
                <tr>
                  <th><input type="checkbox" v-model="selectAll" @change="toggleSelectAll" /></th>
                  <th>Numéro</th>
                  <th>Nom du Projet</th>
                  <th>Budget</th>
                  <th>Statut</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="projet in filteredProjects" :key="projet.id">
                  <td><input type="checkbox" :checked="selectedProjects.includes(projet.id)" @change="toggleSelectProject(projet.id)" /></td>
                  <td>
                    <span class="numero-badge">{{ projet.numero_pro || projet.numero || formatNumero(projet.id) }}</span>
                  </td>
                  <td class="font-bold">{{ projet.nom }}</td>
                  <td class="font-bold">{{ formatCurrency(projet.budget) }}</td>
                  <td><span class="badge" :class="'badge-' + getStatusClass(projet.statut)">{{ projet.statut }}</span></td>
                  <td>
                    <div class="action-buttons">
                      <button @click="goToActivities(projet.id)" class="btn-icon " title="Activités">
<svg viewBox="0 0 24 24" fill="none" stroke="#C75916" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect></svg>
</button>
                      <button @click="viewProject(projet)" class="btn-icon " title="Voir">
<svg viewBox="0 0 24 24" fill="none" stroke="#5900C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>
</button>
                      <button @click="exportGlobalPDF(projet)" class="btn-icon " title="Export PDF" :disabled="isPdfExporting === projet.id">
<svg viewBox="0 0 24 24" fill="none" stroke="#5900C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><text x="9" y="16" font-size="6" font-weight="bold" fill="#5900C7" stroke="none">PDF</text></svg>
</button>
                      <button @click="openModal(projet)" class="btn-icon " title="Modifier">
<svg viewBox="0 0 24 24" fill="none" stroke="#0044C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z"></path></svg>
</button>
                      <button @click="confirmDelete(projet)" class="btn-icon " title="Supprimer">
<svg viewBox="0 0 24 24" fill="none" stroke="#C71616" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line></svg>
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

    <!-- Modals... -->
    <Modal v-if="showModal" @close="closeModal">
      <template #header>{{ editingProject ? 'Modifier le Projet' : 'Nouveau Projet' }}</template>
      <template #body>
        <form @submit.prevent="handleSubmit">
          <div class="form-section"><h3 class="section-title">I. Informations de Base</h3><div class="form-group"><label>Nom du Projet *</label><input v-model="form.nom_pro" type="text" required /></div><div class="form-group"><label>Description *</label><textarea v-model="form.desc_pro" rows="3" required></textarea></div><div class="form-group"><label>Responsable *</label><input v-model="form.responsable_nom" type="text" required /></div><div class="form-group"><label>Vision (ODD)</label><textarea v-model="form.vision_pro" rows="2"></textarea></div><div class="form-group"><label>Observations</label><textarea v-model="form.obser_pro" rows="2"></textarea></div><div class="form-group"><label>Statut *</label><select v-model="form.statut_pro"><option>Nouveau</option><option>EN_COURS</option><option>EN_ATTENTE</option><option>SUSPENDUE</option><option>TERMINE</option><option>ANNULE</option></select></div></div>
          <div class="form-section"><h3 class="section-title">II. Calendrier & Budget</h3><div class="form-row"><div class="form-group"><label>Date Début *</label><input v-model="computedDateDebut" type="text" placeholder="JJ/MM/AAAA" required /><small class="form-text text-muted">Format: JJ/MM/AAAA</small></div><div class="form-group"><label>Date Fin *</label><input v-model="computedDateFin" type="text" placeholder="JJ/MM/AAAA" required /><small class="form-text text-muted">Format: JJ/MM/AAAA</small></div></div><div class="form-group"><label>Budget Total (Ar) *</label><input v-model.number="form.montant_budget" type="number" min="0" required /></div></div>
          <div class="form-section"><h3 class="section-title">III. Type de Projet</h3><div class="form-group"><label>Type *</label><select v-model="form.type_pro"><option>Interne</option><option>Financement</option></select></div></div>
          <div v-if="form.type_pro === 'Financement'" class="form-section financement"><h3 class="section-title">IV. Détails Financement</h3><div class="form-group"><label>Nom du Financeur *</label><input v-model="form.nom_financeur" type="text" /></div><div class="form-group"><label>Statut Demande *</label><select v-model="form.statut_dmd_finan"><option value="">-- Choisir --</option><option>En Cours</option><option>Approuvé</option><option>Rejeté</option><option>En Attente</option></select></div><div class="form-group"><label>Durée Contrat (mois)</label><input v-model.number="form.duree_contrat" type="number" min="1" /></div><div class="form-row"><div class="form-group"><label>Date Demande</label><input v-model="computedDateDmd" type="text" placeholder="JJ/MM/AAAA" /><small class="form-text text-muted">Format: JJ/MM/AAAA</small></div><div class="form-group"><label>Date Validation</label><input v-model="computedDateValid" type="text" placeholder="JJ/MM/AAAA" /><small class="form-text text-muted">Format: JJ/MM/AAAA</small></div></div></div>
          <div v-if="modalError" class="error-message">{{ modalError }}</div>
          <div class="modal-footer"><button type="button" @click="closeModal" class="btn btn-secondary">Annuler</button><button type="submit" class="btn btn-primary" :disabled="submitting">{{ submitting ? 'Enregistrement...' : (editingProject ? 'Modifier' : 'Créer') }}</button></div>
        </form>
      </template>
    </Modal>
    <Modal v-if="showViewModal" @close="showViewModal = false" size="large">
      <template #header>Détails du Projet</template>
      <template #body>
        <div v-if="selectedProject" class="details">
          <div class="detail-section"><h3>I. Informations de Base</h3><div class="detail-grid"><div class="detail-item"><label>Numéro:</label><span>{{ selectedProject.numero_pro || selectedProject.numero || formatNumero(selectedProject.id) }}</span></div><div class="detail-item"><label>Nom:</label><span>{{ selectedProject.nom }}</span></div><div class="detail-item"><label>Description:</label><span>{{ selectedProject.description || '-' }}</span></div><div class="detail-item"><label>Responsable:</label><span>{{ selectedProject.responsable || '-' }}</span></div><div class="detail-item"><label>Statut:</label><span>{{ selectedProject.statut }}</span></div><div class="detail-item" v-if="selectedProject.vision_pro"><label>Vision:</label><span>{{ selectedProject.vision_pro }}</span></div><div class="detail-item" v-if="selectedProject.obser_pro"><label>Observations:</label><span>{{ selectedProject.obser_pro }}</span></div></div></div>
          <div class="detail-section"><h3>II. Calendrier & Budget</h3><div class="detail-grid"><div class="detail-item"><label>Date Début:</label><span>{{ selectedProject.date_debut ? formatDateLong(selectedProject.date_debut) : '-' }}</span></div><div class="detail-item"><label>Date Fin:</label><span>{{ selectedProject.date_fin ? formatDateLong(selectedProject.date_fin) : '-' }}</span></div><div class="detail-item"><label>Budget Total:</label><span>{{ formatCurrency(selectedProject.budget) }}</span></div><div class="detail-item" v-if="selectedProject.taux_execution !== undefined"><label>Taux Exécution:</label><span>{{ selectedProject.taux_execution }}%</span></div></div></div>
          <div class="detail-section"><h3>III. Type de Projet</h3><div class="detail-grid"><div class="detail-item"><label>Type:</label><span>{{ selectedProject.type }}</span></div></div></div>
          <div v-if="selectedProject.type === 'Financement'" class="detail-section"><h3>IV. Détails Financement</h3><div class="detail-grid"><div class="detail-item"><label>Financeur:</label><span>{{ selectedProject.nom_financeur || '-' }}</span></div><div class="detail-item"><label>Statut Demande:</label><span>{{ selectedProject.statut_dmd_finan || '-' }}</span></div><div class="detail-item"><label>Durée Contrat:</label><span>{{ selectedProject.duree_contrat || '-' }}</span></div><div class="detail-item"><label>Date Demande:</label><span>{{ selectedProject.date_dmd ? formatDateLong(selectedProject.date_dmd) : '-' }}</span></div><div class="detail-item"><label>Date Validation:</label><span>{{ selectedProject.date_valid ? formatDateLong(selectedProject.date_valid) : '-' }}</span></div></div></div>
        </div>
        <div class="modal-footer"><button @click="showViewModal = false" class="btn btn-secondary">Fermer</button></div>
      </template>
    </Modal>
    <ConfirmModal v-if="showDeleteModal" title="Supprimer le Projet" :message="`Êtes-vous sûr de vouloir supprimer '${projectToDelete?.nom}' ?`" confirmText="Supprimer" @confirm="handleDelete" @cancel="closeDeleteModal" :loading="submitting"/>
    <ConfirmModal v-if="showBulkDeleteModal" title="Suppression Multiple" :message="`Supprimer ${selectedCount} projet(s) ?`" confirmText="Supprimer" @confirm="handleBulkDelete" @cancel="showBulkDeleteModal = false" :loading="submitting"/>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { projectsAPI } from '@/api/projects'
import { activitiesAPI } from '@/api/activities'
import { actionsAPI } from '@/api/actions'
import { reportsAPI } from '@/api/reports'
import { demandesAPI } from '@/api/demandes'
import Breadcrumb from '@/components/Breadcrumb.vue'
import Modal from '@/components/Modal.vue'
import ConfirmModal from '@/components/ConfirmModal.vue'
import jsPDF from 'jspdf'
import autoTable from 'jspdf-autotable'


const router = useRouter()
const authStore = useAuthStore()

const projects = ref([])
const loading = ref(true)
const error = ref(null)
const stats = ref({ total_budget: 0, projects_en_cours: 0, total_projects: 0 })

const showModal = ref(false)
const showViewModal = ref(false)
const showDeleteModal = ref(false)
const showBulkDeleteModal = ref(false)

const editingProject = ref(null)
const selectedProject = ref(null)
const projectToDelete = ref(null)
const selectedProjects = ref([])
const selectAll = ref(false)

const submitting = ref(false)
const modalError = ref(null)
const isPdfExporting = ref(null); 

// Search and Filtering State
const searchQuery = ref('')
const selectedType = ref('')
const selectedStatus = ref('')
let debounceTimer = null

const form = ref({
  nom_pro: '',
  desc_pro: '',
  responsable_nom: '',
  vision_pro: '',
  obser_pro: '',
  statut_pro: 'Nouveau',
  date_debut: '',
  date_fin: '',
  montant_budget: null,
  type_pro: 'Interne',
  nom_financeur: '',
  statut_dmd_finan: '',
  duree_contrat: null,
  date_dmd: '',
  date_valid: ''
})


const computedDateDebut = computed({
  get: () => {
    if (!form.value.date_debut) return '';
    const [year, month, day] = form.value.date_debut.split('-');
    return `${day}/${month}/${year}`;
  },
  set: (value) => {
    if (!value) {
      form.value.date_debut = '';
      return;
    }
    const parts = value.split('/');
    if (parts.length === 3) {
      const [day, month, year] = parts;
      if (day.length === 2 && month.length === 2 && year.length === 4 &&
          !isNaN(day) && !isNaN(month) && !isNaN(year) &&
          parseInt(month) >= 1 && parseInt(month) <= 12 &&
          parseInt(day) >= 1 && parseInt(day) <= 31) {
        form.value.date_debut = `${year}-${month}-${day}`;
      } else {
        console.error("Invalid date format entered for date_debut:", value);
      }
    } else {
       console.error("Invalid date format entered for date_debut:", value);
    }
  }
});const computedDateFin = computed({
  get: () => {
    if (!form.value.date_fin) return '';
    const [year, month, day] = form.value.date_fin.split('-');
    return `${day}/${month}/${year}`;
  },
  set: (value) => {
    if (!value) {
      form.value.date_fin = '';
      return;
    }
    const parts = value.split('/');
    if (parts.length === 3) {
      const [day, month, year] = parts;
      if (day.length === 2 && month.length === 2 && year.length === 4 &&
          !isNaN(day) && !isNaN(month) && !isNaN(year) &&
          parseInt(month) >= 1 && parseInt(month) <= 12 &&
          parseInt(day) >= 1 && parseInt(day) <= 31) {
        form.value.date_fin = `${year}-${month}-${day}`;
      } else {
        console.error("Invalid date format entered for date_fin:", value);
      }
    } else {
       console.error("Invalid date format entered for date_fin:", value);
    }
  }
});const computedDateDmd = computed({
  get: () => {
    if (!form.value.date_dmd) return '';
    const [year, month, day] = form.value.date_dmd.split('-');
    return `${day}/${month}/${year}`;
  },
  set: (value) => {
    if (!value) {
      form.value.date_dmd = '';
      return;
    }
    const parts = value.split('/');
    if (parts.length === 3) {
      const [day, month, year] = parts;
      if (day.length === 2 && month.length === 2 && year.length === 4 &&
          !isNaN(day) && !isNaN(month) && !isNaN(year) &&
          parseInt(month) >= 1 && parseInt(month) <= 12 &&
          parseInt(day) >= 1 && parseInt(day) <= 31) {
        form.value.date_dmd = `${year}-${month}-${day}`;
      } else {
        console.error("Invalid date format entered for date_dmd:", value);
      }
    } else {
       console.error("Invalid date format entered for date_dmd:", value);
    }
  }
});const computedDateValid = computed({
  get: () => {
    if (!form.value.date_valid) return '';
    const [year, month, day] = form.value.date_valid.split('-');
    return `${day}/${month}/${year}`;
  },
  set: (value) => {
    if (!value) {
      form.value.date_valid = '';
      return;
    }
    const parts = value.split('/');
    if (parts.length === 3) {
      const [day, month, year] = parts;
      if (day.length === 2 && month.length === 2 && year.length === 4 &&
          !isNaN(day) && !isNaN(month) && !isNaN(year) &&
          parseInt(month) >= 1 && parseInt(month) <= 12 &&
          parseInt(day) >= 1 && parseInt(day) <= 31) {
        form.value.date_valid = `${year}-${month}-${day}`;
      } else {
        console.error("Invalid date format entered for date_valid:", value);
      }
    } else {
       console.error("Invalid date format entered for date_valid:", value);
    }
  }
});

// Multi-criteria filtering for projects
// Filters the projects list based on search query (name/number), project type, and status
const filteredProjects = computed(() => {
  let filtered = projects.value;
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase();
    filtered = filtered.filter(p => (p.nom.toLowerCase().includes(query) || (p.numero_pro && p.numero_pro.toLowerCase().includes(query))));
  }
  if (selectedType.value) {
    filtered = filtered.filter(p => p.type === selectedType.value);
  }
  if (selectedStatus.value) {
    filtered = filtered.filter(p => p.statut === selectedStatus.value);
  }
  return filtered;
});

const selectedCount = computed(() => selectedProjects.value.length);

onMounted(() => loadProjects());

async function loadProjects() {
  loading.value = true;
  error.value = null;
  try {
    const [projectsRes, statsRes] = await Promise.all([projectsAPI.getAllProjects(), projectsAPI.getStats()]);
    projects.value = projectsRes.data || [];
    stats.value = statsRes.data;
  } catch (err) {
    error.value = err.response?.data?.msg || 'Erreur de chargement des projets.';
  } finally {
    loading.value = false;
  }
}

// Search input handler with Debouncing
// Prevents immediate API calls/filtering by waiting for 300ms of user inactivity
function onSearch(){clearTimeout(debounceTimer);debounceTimer=setTimeout(()=>loadProjects(),300)}
function formatNumero(id){return`P${id.toString().padStart(5,'0')}`}

function openModal(projet=null){
editingProject.value=projet;
if(projet){
  form.value={
    ...projet,
    nom_pro: projet.nom,
    desc_pro: projet.description,
    responsable_nom: projet.responsable,
    statut_pro: projet.statut,
    montant_budget: projet.budget,
    type_pro: projet.type
  }
} else {
  form.value = {
    nom_pro: '',
    desc_pro: '',
    responsable_nom: '',
    vision_pro: '',
    obser_pro: '',
    statut_pro: 'Nouveau',
    date_debut: '',
    date_fin: '',
    montant_budget: null,
    type_pro: 'Interne',
    nom_financeur: '',
    statut_dmd_finan: '',
    duree_contrat: null,
    date_dmd: '',
    date_valid: ''
  }
}
modalError.value=null;
showModal.value=true
}
function closeModal(){
  showModal.value = false;
  editingProject.value = null;
}
async function viewProject(projet){
try {
    const res = await projectsAPI.getProject(projet.id);
    selectedProject.value = res.data;
  } catch (err) {
    selectedProject.value = projet;
  }
  showViewModal.value = true;
}
function confirmDelete(projet){
  projectToDelete.value = projet;
  showDeleteModal.value = true;
}
function closeDeleteModal(){
  showDeleteModal.value = false;
  projectToDelete.value = null;
}
function confirmBulkDelete(){
  if (selectedProjects.value.length > 0) {
    showBulkDeleteModal.value = true;
  }
}
function toggleSelectAll(){
  selectedProjects.value = selectAll.value ? filteredProjects.value.map(p => p.id) : [];
}
function toggleSelectProject(id){
  const idx = selectedProjects.value.indexOf(id);
  if (idx > -1) {
    selectedProjects.value.splice(idx, 1);
  } else {
    selectedProjects.value.push(id);
  }
}

async function handleSubmit() {
  submitting.value = true;
  modalError.value = null;
  
  // Prepare payload with default values to prevent backend schema errors
  const apiPayload = { 
    ...form.value,
    montant_budget: form.value.montant_budget || 0,
    duree_contrat: form.value.duree_contrat || 0
  };
  
  try {
    if (editingProject.value) {
      await projectsAPI.updateProject(editingProject.value.id, apiPayload);
    } else {
      await projectsAPI.createProject(apiPayload);
    }
    await loadProjects();
    closeModal();
  } catch (err) {
    console.error('Erreur lors de la soumission du projet:', err);
    modalError.value = err.response?.data?.error || err.response?.data?.msg || 'Une erreur est survenue lors de l\'enregistrement.';
  } finally {
    submitting.value = false;
  }
}

async function handleDelete(){
  submitting.value = true;
  try {
    await projectsAPI.deleteProject(projectToDelete.value.id);
    await loadProjects();
    closeDeleteModal();
  } catch (err) {
    alert(err.response?.data?.msg || 'Erreur');
  } finally {
    submitting.value = false;
  }
}
async function handleBulkDelete(){
  submitting.value = true;
  try {
    await Promise.all(selectedProjects.value.map(id => projectsAPI.deleteProject(id)));
    await loadProjects();
    selectedProjects.value = [];
    showBulkDeleteModal.value = false;
  } catch (err) {
    alert(err.response?.data?.msg || 'Erreur');
  } finally {
    submitting.value = false;
  }
}

function goToActivities(projetId) {
  router.push(`/activities/${projetId}`);
}

function formatCurrency(value) {
    if (value === null || value === undefined) return '0 Ar';
    const absoluteValue = Math.abs(value);
    return new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'MGA' })
        .format(absoluteValue)
        .replace(/,00$/, '') 
        .replace('MGA', 'Ar')
        .replace(/ /g, ' ');
}


function formatDateLong(dateString) {
  if (!dateString) return '-';
  const options = { day: '2-digit', month: 'long', year: 'numeric' };
  return new Date(dateString).toLocaleDateString('fr-FR', options);
}

function getStatusClass(statut) {
  const map = {'EN_COURS': 'progress', 'TERMINE': 'success', 'EN_ATTENTE': 'warning', 'ANNULE': 'danger', 'SUSPENDUE': 'suspendue'};
  return map[statut] || 'default';
}

function formatDate(dateInput) {
  if (!dateInput) return '';
  const date = new Date(dateInput);
  const day = String(date.getDate()).padStart(2, '0');
  const month = String(date.getMonth() + 1).padStart(2, '0'); // Months are 0-indexed
  const year = date.getFullYear();
  return `${day}/${month}/${year}`;
}

async function exportGlobalPDF(projet) {
  console.log('exportGlobalPDF: Starting PDF export for project:', projet.nom);
  console.log('exportGlobalPDF: Project ID being processed:', projet.id);
  isPdfExporting.value = projet.id;
  try {
    const doc = new jsPDF();
    
    // --- Start: Add Logo ---
    const logoImg = new Image();
    logoImg.src = '/logo.png'; // Assuming /logo.png is accessible from the root
    await new Promise((resolve, reject) => {
      logoImg.onload = resolve;
      logoImg.onerror = reject;
    });
    // Add image to PDF (e.g., top-left corner)
    doc.addImage(logoImg, 'PNG', 14, 10, 30, 30); // x, y, width, height
    // --- End: Add Logo ---

    const today = formatDate(new Date());
    console.log('exportGlobalPDF: Current Date:', today);

    console.log('exportGlobalPDF: Fetching report and activities...');
    const [reportRes, activitiesRes] = await Promise.all([
      reportsAPI.getProjectReport(projet.id),
      activitiesAPI.getAllActivities(projet.id)
    ]);
    const reportData = reportRes.data;
    const activities = activitiesRes.data || [];
    console.log('exportGlobalPDF: Fetched activities (raw):', activities);
    console.log('exportGlobalPDF: Report Data (res):', reportRes);
    console.log('exportGlobalPDF: Report Data (processed):', reportData);
    console.log('exportGlobalPDF: Activities Data (res):', activitiesRes);
    console.log('exportGlobalPDF: Activities Data (processed):', activities);

    console.log('exportGlobalPDF: Fetching actions for each activity...');
    const activitiesWithActions = await Promise.all(
      activities.map(async (activity) => {
        if (!activity.id_activ) {
          console.error('exportGlobalPDF: Skipping actions fetch for activity due to undefined id_activ:', activity);
          return { ...activity, actions: [] };
        }
        console.log('exportGlobalPDF: Fetching actions for activity ID:', activity.id_activ);
        const actionsRes = await actionsAPI.getActions(activity.id_activ);
        console.log('exportGlobalPDF: Actions for activity', activity.id_activ, ':', actionsRes.data);
        return { ...activity, actions: actionsRes.data || [] };
      })
    );
    console.log('exportGlobalPDF: Activities with Actions (final):', activitiesWithActions);

    // Fetch demands for each activity and compile for the project
    const allDemandesForProject = [];
    for (const activity of activities) {
      if (activity.id_activ) { // Ensure activity ID exists
        const demandesRes = await demandesAPI.getDemandes(activity.id_activ);
        if (demandesRes.data && demandesRes.data.length > 0) {
          allDemandesForProject.push(...demandesRes.data.map(d => ({ ...d, nom_activite: activity.nom_activ })));
        }
      }
    }
    console.log('exportGlobalPDF: All Demandes for Project:', allDemandesForProject);
    
    
    let totalEntreesReelles = 0;
    let totalDepensesReelles = 0;

    for (const activity of activitiesWithActions) {
      for (const action of activity.actions) {
        if (action.type === 'ENTREE') {
          totalEntreesReelles += action.montant;
        } else if (action.type === 'SORTIE') {
          totalDepensesReelles += action.montant;
        }
      }
    }

    const soldeNetFinal = totalEntreesReelles - totalDepensesReelles;
    console.log(`exportGlobalPDF: Calculated Totals - Entrees: ${totalEntreesReelles}, Sorties: ${totalDepensesReelles}, Solde Net Final: ${soldeNetFinal}`);

    // PDF Header
    doc.setFontSize(18);
    doc.setFont('helvetica', 'bold');
    doc.text('RAPPORT FINANCIER GLOBAL', 105, 25, { align: 'center' }); // Adjusted Y position
    
    doc.setFontSize(12);
    doc.setFont('helvetica', 'normal');
    doc.text(`Projet: ${projet.nom}`, 14, 40); // Use actual project name
    doc.text(`Date de génération: ${today}`, 196, 40, { align: 'right' }); // Adjusted Y position
    console.log('exportGlobalPDF: PDF Header added.');

    // Section 1: Financial Summary
    autoTable(doc, {
      startY: 55, // Adjusted startY
      head: [['Synthèse Financière du Projet', '']],
      body: [
        ['Budget Total Prévu', formatCurrency(projet.budget)],
        ['Total Entrées Réelles', formatCurrency(totalEntreesReelles)],
        ['Total Dépenses Réelles', formatCurrency(totalDepensesReelles)],
        ['Solde Net Final', formatCurrency(soldeNetFinal)],
        ['Statut Actuel du Projet', projet.statut],
      ],
      theme: 'grid',
      headStyles: { fillColor: [22, 160, 133], textColor: 255 },
    });
    console.log('exportGlobalPDF: Financial Summary Table added. Current Y position:', doc.lastAutoTable.finalY);

    // Section 2: Activity Breakdown
    autoTable(doc, {
      startY: doc.lastAutoTable.finalY + 15, // Adjusted spacing
      head: [['Répartition par Activité']],
      headStyles: { fillColor: [41, 128, 185], textColor: 255 },
      bodyStyles: { fontSize: 10 } // Smaller font for body content
    });

    const activitiesBody = activities.map(act => [
      act.nom_activ,
      formatCurrency(act.budget_previsionnel),
      formatCurrency(act.budget_reel),
      act.statut_activ
    ]);
    console.log('exportGlobalPDF: Activities Body Data for table:', activitiesBody);

    autoTable(doc, {
      startY: doc.lastAutoTable.finalY,
      head: [['Nom de l\'Activité', 'Budget Prévu', 'Budget Réel', 'Statut']],
      body: activitiesBody,
      theme: 'striped',
      headStyles: { fontSize: 10 }, // Smaller font for activity table header
      columnStyles: { // Adjust column widths for activity table
        0: { cellWidth: 70 }, // Nom de l\'Activité
        1: { cellWidth: 40 }, // Budget Prévu
        2: { cellWidth: 40 }, // Budget Réel
        3: { cellWidth: 40 }  // Statut
      }
    });
    console.log('exportGlobalPDF: Activity Breakdown Table added. Current Y position:', doc.lastAutoTable.finalY);


    // Section 3: Transaction Details
    autoTable(doc, {
        startY: doc.lastAutoTable.finalY + 15, // Adjusted spacing
        head: [['Détails des Transactions Financières']],
        headStyles: { fillColor: [41, 128, 185], textColor: 255 }
    });
    console.log('exportGlobalPDF: Transaction Details Section Header added. Current Y position:', doc.lastAutoTable.finalY);


    for (const activity of activitiesWithActions) {
      if (activity.actions.length > 0) {
        console.log('exportGlobalPDF: Adding actions for activity:', activity.nom_activ);
        autoTable(doc, {
          startY: doc.lastAutoTable.finalY + 5, // Small spacing before activity actions table
          head: [[`Activité: ${activity.nom_activ}`]],
          headStyles: { fillColor: [241, 196, 15], textColor: 50, fontStyle: 'bold', fontSize: 12 }, // Bold and larger font
        });

        const actionsBody = activity.actions.map(act => [
          formatDate(act.date),
          act.nom, // Action name is 'nom' from backend, not 'nom_activ'
          act.categorie,
          act.type,
          formatCurrency(act.montant),
          act.justificatif_url ? 'Oui' : 'Non' // New column for justificatif
        ]);
        console.log('exportGlobalPDF: Actions Body Data for table (Activity', activity.nom_activ, '):', actionsBody);
        
        autoTable(doc, {
          startY: doc.lastAutoTable.finalY,
          head: [['Date', 'Nom/Désignation', 'Catégorie', 'Type', 'Montant', 'Justificatif']],
          body: actionsBody,
          theme: 'grid',
          headStyles: { fontSize: 9 }, // Smaller font for action table header
          bodyStyles: { fontSize: 8 }, // Even smaller font for action table body
          columnStyles: { // Adjust column widths for action table
            0: { cellWidth: 25 }, // Date
            1: { cellWidth: 50 }, // Nom/Désignation
            2: { cellWidth: 30 }, // Catégorie
            3: { cellWidth: 20 }, // Type
            4: { cellWidth: 35 }, // Montant
            5: { cellWidth: 30 }  // Justificatif (New)
          },
          didDrawCell: (data) => {
            if (data.column.index === 3 && data.cell.section === 'body') {
              if (data.cell.raw === 'ENTREE') {
                doc.setTextColor(39, 174, 96); // Green
              } else if (data.cell.raw === 'SORTIE') {
                doc.setTextColor(192, 57, 43); // Red
              }
            }
          },
          willDrawCell: () => {
             doc.setTextColor(40); // Reset color for other cells
          }
        });
        console.log('exportGlobalPDF: Actions table added for activity:', activity.nom_activ, '. Current Y position:', doc.lastAutoTable.finalY);
      } else {
        console.log('exportGlobalPDF: No actions for activity:', activity.nom_activ);
      }
    }

    // Section: Demandes de Ressources
    if (allDemandesForProject.length > 0) {
      autoTable(doc, {
        startY: doc.lastAutoTable.finalY + 15,
        head: [['Demandes de Ressources']],
        headStyles: { fillColor: [74, 144, 226], textColor: 255 } // A new color for this section
      });

      const demandesBody = allDemandesForProject.map(demande => [
        demande.designation,
        demande.quant_prev,
        formatCurrency(demande.prix_unitaire_prev),
        demande.statut,
        demande.nom_activite // Added activity name for context
      ]);

      autoTable(doc, {
        startY: doc.lastAutoTable.finalY,
        head: [['Désignation', 'Quantité', 'Prix Unitaire', 'Statut', 'Activité']],
        body: demandesBody,
        theme: 'grid',
        headStyles: { fontSize: 10 },
        bodyStyles: { fontSize: 8 },
        columnStyles: {
          0: { cellWidth: 50 },
          1: { cellWidth: 20 },
          2: { cellWidth: 35 },
          3: { cellWidth: 30 },
          4: { cellWidth: 50 }
        }
      });
      console.log('exportGlobalPDF: Demandes de Ressources table added. Current Y position:', doc.lastAutoTable.finalY);
    }

    // Footer
    const finalY = doc.lastAutoTable.finalY; // Use the finalY from the last drawn table
    doc.setFontSize(14);
    doc.setFont('helvetica', 'bold');
    doc.text('Solde Net Final:', 14, finalY + 30); // Adjusted spacing
    doc.text(formatCurrency(soldeNetFinal), 196, finalY + 30, { align: 'right' }); // Adjusted spacing
    console.log('exportGlobalPDF: Footer added. Final Y position:', finalY + 30);

    // Save the PDF
    doc.save(`Rapport_Global_${projet.nom.replace(/\s/g, '_')}.pdf`);
    console.log('exportGlobalPDF: PDF save command executed!');

  } catch (err) {
    console.error("exportGlobalPDF: Error during PDF generation:", err);
    alert(`Impossible de générer le rapport PDF. Erreur: ${err.message}. Veuillez vérifier la console pour plus de détails.`);
  } finally {
    isPdfExporting.value = null;
    console.log('exportGlobalPDF: PDF export process finished.');
  }
}
</script>

<style scoped>
.projects-page { min-height: 100vh; background: #f5f7fa; }
.navbar { background: #fff; box-shadow: 0 2px 8px rgba(0,0,0,0.1); padding: 16px 0; position: sticky; top: 0; z-index: 100; border-bottom: 3px solid #1e3c72; }
.nav-content { max-width: 1400px; margin: 0 auto; padding: 0 20px; display: flex; justify-content: space-between; align-items: center; }
.logo-container { display: flex; align-items: center; gap: 12px; }
.logo { height: 60px; }
.app-name { color: #1e3c72; font-size: 24px; font-weight: 700; }
.breadcrumb-wrapper { flex: 1; display: flex; justify-content: center; }
.nav-right { display: flex; align-items: center; gap: 16px; margin-left: 150px; }
.user-info-container { display: flex; align-items: center; gap: 12px; padding: 8px 16px; background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%); border-radius: 25px; border: 2px solid #dee2e6; cursor: pointer; }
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
.user-details { display: flex; flex-direction: column; align-items: flex-start; }
.user-email { color: #2c3e50; font-size: 13px; font-weight: 600; }
.user-role { background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); color: white; padding: 2px 8px; border-radius: 10px; font-size: 10px; font-weight: 700; text-transform: uppercase; }
.main-content { padding: 30px 20px; }
.container { max-width: 1400px; margin: 0 auto; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 30px; background: white; padding: 30px; border-radius: 12px; box-shadow: 0 2px 8px rgba(30,60,114,0.1); }
.page-header h1 { margin: 0 0 8px 0; color: #1e3c72; font-size: 32px; }
.subtitle { margin: 0; color: #666; font-size: 16px; }
.header-buttons { display: flex; gap: 12px; }
.loading-state, .error-state { text-align: center; padding: 60px 20px; background: white; border-radius: 12px; }
.spinner { width: 50px; height: 50px; border: 4px solid #f3f3f3; border-top: 4px solid #1e3c72; border-radius: 50%; animation: spin 1s linear infinite; margin: 0 auto 20px; }
@keyframes spin { to { transform: rotate(360deg); } }
.stats-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }
.stat-card { background: white; padding: 20px; border-radius: 12px; box-shadow: 0 2px 8px rgba(30,60,114,0.1); display: flex; flex-direction: column; gap: 8px; border-left: 4px solid #1e3c72; }
.stat-label { color: #666; font-size: 14px; }
.stat-value { color: #1e3c72; font-size: 28px; font-weight: 700; }
.search-section { background: white; padding: 20px; border-radius: 12px; box-shadow: 0 2px 8px rgba(30,60,114,0.1); margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 15px; }
.search-container { display: flex; flex: 1; min-width: 300px; }
.search-input { flex: 1; padding: 12px 16px; border: 2px solid #dee2e6; border-radius: 8px 0 0 8px; font-size: 14px; }
.search-input:focus { outline: none; border-color: #1e3c72; }
.search-btn { padding: 12px 24px; background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); color: white; border: none; border-radius: 0 8px 8px 0; cursor: pointer; }
.filter-options { display: flex; gap: 10px; align-items: center; }
.filter-select { padding: 12px 16px; border: 2px solid #dee2e6; border-radius: 8px; font-size: 14px; background: white; min-width: 150px; }
.table-card { background: white; border-radius: 12px; box-shadow: 0 2px 8px rgba(30,60,114,0.1); overflow: hidden; }
.table { width: 100%; border-collapse: collapse; }
.table th { text-align: left; padding: 16px; background: #f8f9fa; color: #666; font-weight: 600; font-size: 14px; text-transform: uppercase; border-bottom: 2px solid #dee2e6; }
.table td { padding: 16px; border-bottom: 1px solid #e9ecef; }
.table tbody tr:hover { background: #f8f9fa; }
.font-bold { font-weight: 600; color: #1e3c72; }
.numero-badge { display: inline-block; background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); color: white; padding: 6px 12px; border-radius: 20px; font-size: 12px; font-weight: 700; }
.badge { display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 600; text-transform: uppercase; }
.badge-progress { background: #e3f2fd; color: #1e3c72; }
.badge-success { background: #e8f5e9; color: #388e3c; }
.badge-warning { background: #fff3e0; color: #f57c00; }
.badge-danger { background: #ffebee; color: #d32f2f; }
.badge-suspendue { background: #6c757d; color: #fff; }
.badge-default { background: #f5f5f5; color: #757575; }
.action-buttons { display: flex; gap: 8px; justify-content: center; }






.btn { padding: 12px 24px; border: none; border-radius: 8px; font-size: 16px; font-weight: 600; cursor: pointer; }
.btn-primary { background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); color: white; box-shadow: 0 4px 12px rgba(30,60,114,0.3); }
.btn-secondary { background: #6c757d; color: white; }
.btn-danger-outline { background: white; color: #dc3545; border: 2px solid #dc3545; display: flex; align-items: center; gap: 8px; }
.btn:disabled { opacity: 0.6; cursor: not-allowed; }
.button-spinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}
.form-section { margin-bottom: 24px; padding: 20px; background: #f8f9fa; border-radius: 12px; }
.section-title { color: #1e3c72; font-size: 18px; font-weight: 700; margin: 0 0 16px 0; padding-bottom: 8px; border-bottom: 2px solid #1e3c72; }
.form-group { margin-bottom: 16px; }
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
label { display: block; margin-bottom: 6px; color: #444; font-weight: 500; font-size: 14px; }
input, textarea, select { width: 100%; padding: 12px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px; }
.modal-footer { display: flex; gap: 12px; justify-content: flex-end; margin-top: 24px; padding-top: 24px; border-top: 1px solid #e9ecef; }
.details-content { max-height: 70vh; overflow-y: auto; }
</style>


