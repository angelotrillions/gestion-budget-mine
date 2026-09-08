<template>
  <div class="dashboard-wrapper">
    <!-- Sidebar -->
    <aside class="sidebar" :class="{ 'active': sidebarActive }">
      <div class="sidebar-header">
        <img src="/logo.png" alt="CEDII Logo" class="sidebar-logo" />
      </div>
      <nav class="sidebar-nav">
        <a href="#" class="nav-item" @click.prevent="goToDashboard" title="Dashboard">
          <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <rect x="3" y="3" width="7" height="7"></rect>
            <rect x="14" y="3" width="7" height="7"></rect>
            <rect x="14" y="14" width="7" height="7"></rect>
            <rect x="3" y="14" width="7" height="7"></rect>
          </svg>
        </a>
        <a href="#" class="nav-item" @click.prevent="goToProjects" title="Projets">
          <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path>
          </svg>
        </a>
        <a href="#" class="nav-item active" title="Rapports Détaillés">
          <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
            <polyline points="14 2 14 8 20 8"></polyline>
            <line x1="16" y1="13" x2="8" y2="13"></line>
            <line x1="16" y1="17" x2="8" y2="17"></line>
            <polyline points="10 9 9 9 8 9"></polyline>
          </svg>
        </a>
      </nav>
      <div class="sidebar-footer">
        <!-- Logout Button -->
        <button @click="handleLogout" class="logout-button">
          <svg class="logout-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path>
            <polyline points="16 17 21 12 16 7"></polyline>
            <line x1="21" y1="12" x2="9" y2="12"></line>
          </svg>
          <span class="logout-text">Déconnexion</span>
        </button>
      </div>
    </aside>

    <!-- Main Content -->
    <div class="main-wrapper">
      <!-- Top Header -->
      <header class="top-header">
        <div class="header-left">
          <button class="menu-button" @click="toggleSidebar">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="3" y1="12" x2="21" y2="12"></line>
              <line x1="3" y1="6" x2="21" y2="6"></line>
              <line x1="3" y1="18" x2="21" y2="18"></line>
            </svg>
          </button>
          <div>
            <h2 class="page-title">Rapport Financier Détaillé</h2>
            <p class="page-subtitle">Analyse budgétaire par projet et activité</p>
          </div>
        </div>
        <div class="header-center">
          <div class="current-date">
            <svg class="date-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
              <rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect>
              <line x1="16" y1="2" x2="16" y2="6"></line>
              <line x1="8" y1="2" x2="8" y2="6"></line>
              <line x1="3" y1="10" x2="21" y2="10"></line>
            </svg>
            <span class="date-text">{{ getCurrentDate() }}</span>
          </div>
        </div>
        <div class="header-right">
          <div class="user-info">
            <span class="user-name">{{ getUserName() }}</span>
            <span v-if="authStore.role" class="user-role">{{ authStore.role }}</span>
          </div>
          <div class="user-avatar" title="L'avatar peut être changé depuis le Dashboard">
            <img v-if="authStore.user?.avatar_url" :src="`http://localhost:5000${authStore.user.avatar_url}`" alt="Avatar" class="avatar-img" />
            <span v-else>{{ getUserInitials() }}</span>
          </div>
        </div>
      </header>

      <!-- Main Content Area -->
      <main class="content-area">
        <!-- SECTION 1: Filtres -->
        <div class="section-card filters-section">
          <h3 class="section-title">
            <svg class="title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
              <polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"></polygon>
            </svg>
            Filtres et Export
          </h3>

          <div class="filters-container">
            <!-- Search Bar with modern design -->
            <div class="search-section">
              <div class="search-header">
                <svg class="search-header-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                  <circle cx="11" cy="11" r="8"></circle>
                  <path d="m21 21-4.35-4.35"></path>
                </svg>
                <h4 class="search-title">Rechercher un projet</h4>
              </div>

              <div class="search-input-wrapper">
                <div class="search-input-group">
                  <input
                    v-model="searchQuery"
                    type="text"
                    class="filter-input search-input"
                    :class="{ 'input-valid': isValidProject, 'input-invalid': searchQuery && !isValidProject && filteredProjects.length === 0 }"
                    placeholder="Tapez pour rechercher un projet..."
                    @input="handleSearchInput"
                    @keyup.enter="handleSearchButton"
                    @focus="showSuggestions = true"
                    @blur="handleBlur"
                  />

                  <!-- Validation icon -->
                  <svg v-if="isValidProject" class="validation-icon valid" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <polyline points="20 6 9 17 4 12"></polyline>
                  </svg>
                  <svg v-else-if="searchQuery && filteredProjects.length === 0" class="validation-icon invalid" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <circle cx="12" cy="12" r="10"></circle>
                    <line x1="15" y1="9" x2="9" y2="15"></line>
                    <line x1="9" y1="9" x2="15" y2="15"></line>
                  </svg>

                  <button
                    @click="handleSearchButton"
                    class="btn-search-modern"
                    :disabled="!isValidProject || loading"
                    :title="isValidProject ? 'Charger le rapport' : 'Sélectionnez un projet dans la liste'"
                  >
                    <svg v-if="!loading" class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                      <polyline points="9 18 15 12 9 6"></polyline>
                    </svg>
                    <span v-if="loading" class="spinner-small"></span>
                    <span>{{ loading ? 'Chargement...' : 'Rechercher' }}</span>
                  </button>
                </div>

                <!-- Suggestions Dropdown -->
                <div v-if="showSuggestions && searchQuery && filteredProjects.length > 0" class="suggestions-dropdown">
                  <div class="suggestions-header">
                    <span class="suggestions-count">{{ filteredProjects.length }} projet(s) trouvé(s)</span>
                  </div>
                  <div
                    v-for="project in filteredProjects.slice(0, 8)"
                    :key="project.id"
                    class="suggestion-item"
                    @mousedown="selectProject(project)"
                  >
                    <div class="suggestion-content">
                      <svg class="suggestion-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                        <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path>
                      </svg>
                      <span class="suggestion-name" v-html="highlightMatch(project.nom)"></span>
                    </div>
                    <span class="suggestion-badge">#{{ project.id }}</span>
                  </div>
                  <div v-if="filteredProjects.length > 8" class="suggestions-footer">
                    +{{ filteredProjects.length - 8 }} autres projets
                  </div>
                </div>

                <!-- Helper text with icon -->
                <div v-if="searchQuery && filteredProjects.length === 0 && !isValidProject" class="helper-message error-message">
                  <svg class="helper-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <circle cx="12" cy="12" r="10"></circle>
                    <line x1="12" y1="8" x2="12" y2="12"></line>
                    <line x1="12" y1="16" x2="12.01" y2="16"></line>
                  </svg>
                  <span>Aucun projet ne correspond à votre recherche</span>
                </div>
                <div v-else-if="isValidProject" class="helper-message success-message">
                  <svg class="helper-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                    <polyline points="22 4 12 14.01 9 11.01"></polyline>
                  </svg>
                  <span><strong>Projet sélectionné:</strong> {{ matchedProject?.nom }}</span>
                </div>
              </div>
            </div>

            <div class="filter-group">
              <label for="status-filter" class="filter-label">Statut du Projet:</label>
              <select id="status-filter" v-model="selectedStatus" @change="loadReportData" class="filter-select">
                <option value="">Tous statuts</option>
                <option value="Nouveau">Nouveau</option>
                <option value="EN_COURS">En Cours</option>
                <option value="EN_ATTENTE">En Attente</option>
                <option value="TERMINE">Terminé</option>
                <option value="ANNULE">Annulé</option>
                <option value="SUSPENDUE">Suspendu</option>
              </select>
            </div>

            <!-- Export Buttons Section -->
            <div class="export-section">
              <button
                @click="exportCSV"
                class="btn-export btn-csv"
                :disabled="!reportData || loading"
              >
                <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                  <polyline points="7 10 12 15 17 10"></polyline>
                  <line x1="12" y1="15" x2="12" y2="3"></line>
                </svg>
                Exporter CSV
              </button>
              <button
                @click="exportPDF"
                class="btn-export btn-pdf"
                :disabled="!reportData || loading"
              >
                <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                  <polyline points="7 10 12 15 17 10"></polyline>
                  <line x1="12" y1="15" x2="12" y2="3"></line>
                </svg>
                Exporter PDF
              </button>
            </div>
          </div>
        </div>

        <!-- Loading State -->
        <div v-if="loading" class="loading-container">
          <div class="spinner"></div>
          <p>Chargement du rapport...</p>
        </div>

        <!-- Error State -->
        <div v-else-if="error" class="error-container">
          <p class="error-message">{{ error }}</p>
          <button @click="loadReportData" class="btn-retry">Réessayer</button>
        </div>

        <!-- No Project Selected -->
        <div v-else-if="!selectedProjectId" class="info-container">
          <svg class="info-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <circle cx="12" cy="12" r="10"></circle>
            <line x1="12" y1="16" x2="12" y2="12"></line>
            <line x1="12" y1="8" x2="12.01" y2="8"></line>
          </svg>
          <p class="info-message">Veuillez sélectionner un projet pour afficher le rapport</p>
        </div>

        <!-- Report Content -->
        <div v-else-if="reportData" class="report-content">
          <!-- SECTION 2: Informations Projet -->
          <div class="section-card project-info">
            <h3 class="section-title">
              <svg class="title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path>
              </svg>
              {{ reportData.projet.nom }}
            </h3>
            <div class="project-meta">
              <span class="meta-item">
                <strong>Budget Projet:</strong> {{ formatCurrency(reportData.projet.budget) }}
              </span>
            </div>
          </div>

          <!-- SECTION 3: Tableau Détaillé par Activité -->
          <div class="section-card table-section">
            <h3 class="section-title">
              <svg class="title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <line x1="8" y1="6" x2="21" y2="6"></line>
                <line x1="8" y1="12" x2="21" y2="12"></line>
                <line x1="8" y1="18" x2="21" y2="18"></line>
                <line x1="3" y1="6" x2="3.01" y2="6"></line>
                <line x1="3" y1="12" x2="3.01" y2="12"></line>
                <line x1="3" y1="18" x2="3.01" y2="18"></line>
              </svg>
              Suivi par Activité
            </h3>

            <div class="table-wrapper">
              <table class="report-table">
                <thead>
                  <tr>
                    <th>Activité</th>
                    <th>Budget Prévu</th>
                    <th>Dépense Réelle</th>
                    <th>Écart Budgétaire</th>
                    <th>Taux d'Exécution</th>
                    <th>Solde Restant</th>
                    <th>Détails</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="activity in reportData.activities" :key="activity.id">
                    <td class="activity-name">{{ activity.nom }}</td>
                    <td class="amount">{{ formatCurrency(activity.budget_previsionnel) }}</td>
                    <td class="amount">{{ formatCurrency(activity.budget_reel) }}</td>
                    <td class="amount" :class="getEcartClass(activity.ecart_budgetaire)">
                      {{ formatCurrency(activity.ecart_budgetaire) }}
                    </td>
                    <td>
                      <div class="progress-cell">
                        <div class="progress-bar-wrapper">
                          <div
                            class="progress-bar"
                            :style="{ width: Math.min(activity.taux_execution, 100) + '%' }"
                            :class="getProgressClass(activity.taux_execution)"
                          ></div>
                        </div>
                        <span class="progress-text">{{ activity.taux_execution.toFixed(2) }}%</span>
                      </div>
                    </td>
                    <td class="amount">
                      {{ formatCurrency(activity.budget_previsionnel - activity.budget_reel) }}
                    </td>
                    <td>
                      <button
                        @click="viewActivityDetails(activity.id)"
                        class="btn-details"
                        title="Voir les détails"
                      >
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                          <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
                          <circle cx="12" cy="12" r="3"></circle>
                        </svg>
                      </button>
                    </td>
                  </tr>

                  <!-- Ligne "Aucune activité" si vide -->
                  <tr v-if="!reportData.activities || reportData.activities.length === 0">
                    <td colspan="7" class="no-data">Aucune activité trouvée pour ce projet</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- SECTION 4: Total Sommaire -->
          <div class="section-card totals-section">
            <h3 class="section-title">
              <svg class="title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <line x1="12" y1="1" x2="12" y2="23"></line>
                <path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path>
              </svg>
              Résumé Financier
            </h3>

            <div class="totals-grid">
              <div class="total-card primary">
                <span class="total-label">Budget Prévisionnel Total</span>
                <span class="total-value">{{ formatCurrency(reportData.totaux.budget_previsionnel) }}</span>
              </div>

              <div class="total-card danger">
                <span class="total-label">Dépense Réelle Totale</span>
                <span class="total-value">{{ formatCurrency(reportData.totaux.budget_reel) }}</span>
              </div>

              <div class="total-card" :class="getEcartClass(reportData.totaux.ecart_budgetaire)">
                <span class="total-label">Écart Budgétaire</span>
                <span class="total-value">{{ formatCurrency(reportData.totaux.ecart_budgetaire) }}</span>
              </div>

              <div class="total-card info">
                <span class="total-label">Solde Restant Global</span>
                <span class="total-value">
                  {{ formatCurrency(reportData.totaux.budget_previsionnel - reportData.totaux.budget_reel) }}
                </span>
              </div>

              <div class="total-card warning">
                <span class="total-label">Taux d'Exécution Global</span>
                <span class="total-value">{{ reportData.totaux.taux_execution.toFixed(2) }}%</span>
                <div class="progress-bar-wrapper">
                  <div
                    class="progress-bar"
                    :style="{ width: Math.min(reportData.totaux.taux_execution, 100) + '%' }"
                    :class="getProgressClass(reportData.totaux.taux_execution)"
                  ></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { reportsAPI } from '../api/reports'
import { projectsAPI } from '../api/projects'
import { jsPDF } from 'jspdf'
import 'jspdf-autotable'

const router = useRouter()
const authStore = useAuthStore()

const sidebarActive = ref(false)
const toggleSidebar = () => {
  sidebarActive.value = !sidebarActive.value
}

// Data
const loading = ref(false)
const error = ref(null)
const projects = ref([])
const selectedProjectId = ref(null)
const reportData = ref(null)

// Search functionality
const searchQuery = ref('')
const matchedProject = ref(null)
const isValidProject = ref(false)
const filteredProjects = ref([])
const showSuggestions = ref(false)
const selectedStatus = ref('')

// Methods
const getCurrentDate = () => {
  const today = new Date()
  return today.toLocaleDateString('fr-FR', {
    weekday: 'long',
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

const getUserName = () => {
  return authStore.user?.prenom || 'Utilisateur'
}

const getUserInitials = () => {
  const user = authStore.user
  if (!user) return 'U'
  const first = user.prenom?.[0] || ''
  const last = user.nom?.[0] || ''
  return (first + last).toUpperCase()
}

const formatCurrency = (amount) => {
  if (amount === null || amount === undefined) return '0 Ar'
  const absoluteAmount = Math.abs(amount)
  return new Intl.NumberFormat('fr-MG', {
    style: 'currency',
    currency: 'MGA',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0
  }).format(absoluteAmount).replace('MGA', 'Ar')
}

const getEcartClass = (ecart) => {
  if (ecart > 0) return 'positive' // Sous-dépense (vert)
  if (ecart < 0) return 'negative' // Sur-dépense (rouge)
  return 'neutral' // Exactly the budget
}

const getProgressClass = (taux) => {
  if (taux < 50) return 'low'
  if (taux < 80) return 'medium'
  return 'high'
}

const loadProjects = async () => {
  console.log('🔄 Loading projects...')
  try {
    const response = await projectsAPI.getAllProjects()
    projects.value = response.data
    console.log('✅ Projects loaded:', projects.value.length, 'projects')
    console.log('📋 Projects list:', projects.value.map(p => p.nom))
  } catch (err) {
    console.error('❌ Erreur chargement projets:', err)
    error.value = 'Impossible de charger la liste des projets'
  }
}

// Search handler - filter and validate
const handleSearchInput = () => {
  const query = searchQuery.value.trim()
  showSuggestions.value = true

  if (!query) {
    filteredProjects.value = []
    isValidProject.value = false
    matchedProject.value = null
    selectedProjectId.value = null
    reportData.value = null
    return
  }

  // Filter projects that CONTAIN the query (partial match)
  filteredProjects.value = projects.value.filter(project =>
    project.nom.toLowerCase().includes(query.toLowerCase())
  )

  console.log(`🔍 Search for "${query}":`, filteredProjects.value.length, 'matches')

  // Check for EXACT match to enable button
  const exactMatch = filteredProjects.value.find(
    project => project.nom.toLowerCase() === query.toLowerCase()
  )

  if (exactMatch) {
    console.log('✅ Exact match found:', exactMatch.nom)
    isValidProject.value = true
    matchedProject.value = exactMatch
    selectedProjectId.value = exactMatch.id
  } else {
    isValidProject.value = false
    matchedProject.value = null
    selectedProjectId.value = null
  }
}

// Select project from suggestions
const selectProject = (project) => {
  console.log('📌 Project selected from suggestions:', project.nom)
  searchQuery.value = project.nom
  matchedProject.value = project
  selectedProjectId.value = project.id
  isValidProject.value = true
  showSuggestions.value = false
  filteredProjects.value = []
}

// Handle blur to close suggestions
const handleBlur = () => {
  setTimeout(() => {
    showSuggestions.value = false
  }, 200)
}

// Highlight matching text
const highlightMatch = (text) => {
  if (!searchQuery.value) return text
  const query = searchQuery.value.trim()
  const regex = new RegExp(`(${query})`, 'gi')
  return text.replace(regex, '<mark>$1</mark>')
}

// Handle search button click
const handleSearchButton = () => {
  console.log('🔍 Button clicked! isValidProject:', isValidProject.value)
  console.log('🔍 selectedProjectId:', selectedProjectId.value)

  if (isValidProject.value && selectedProjectId.value) {
    console.log('✅ Loading report...')
    loadReportData()
  } else {
    console.log('❌ Invalid project name')
    alert('Veuillez taper le nom exact du projet')
  }
}

const loadReportData = async () => {
  console.log('📊 loadReportData called with selectedProjectId:', selectedProjectId.value)

  if (!selectedProjectId.value) {
    console.log('⚠️ No project ID, aborting')
    reportData.value = null
    selectedStatus.value = ''; // Reset status if no project is selected
    return
  }

  loading.value = true
  error.value = null
  console.log('⏳ Loading set to true...')

  try {
    console.log('📡 Calling API getProjectReport for ID:', selectedProjectId.value, 'with status:', selectedStatus.value)
    const response = await reportsAPI.getProjectReport(selectedProjectId.value, { status: selectedStatus.value })
    console.log('✅ API Response received:', response.data)
    reportData.value = response.data
    console.log('✅ reportData set successfully')
  } catch (err) {
    console.error('❌ Erreur chargement rapport:', err)
    console.error('❌ Error details:', err.response?.data)
    if (err.response?.data?.msg) {
      error.value = err.response.data.msg
    } else {
      error.value = 'Impossible de charger le rapport'
    }
  } finally {
    loading.value = false
    console.log('✅ Loading set to false')
  }
}

const viewActivityDetails = (activityId) => {
  // TODO: Implement navigation to transaction/expenditure details
  console.log('View activity details:', activityId)
  alert(`Fonction à implémenter: Voir les actions/dépenses de l'activité ${activityId}`)
}

const exportCSV = () => {
  if (!reportData.value) return

  const rows = []

  // Header
  rows.push(['Activité', 'Budget Prévu', 'Dépense Réelle', 'Écart Budgétaire', 'Taux Exécution (%)', 'Solde Restant'])

  // Data rows
  reportData.value.activities.forEach(act => {
    rows.push([
      act.nom,
      act.budget_previsionnel,
      act.budget_reel,
      act.ecart_budgetaire,
      act.taux_execution.toFixed(2),
      act.budget_previsionnel - act.budget_reel
    ])
  })

  // Totals row
  rows.push([])
  rows.push([
    'TOTAL',
    reportData.value.totaux.budget_previsionnel,
    reportData.value.totaux.budget_reel,
    reportData.value.totaux.ecart_budgetaire,
    reportData.value.totaux.taux_execution.toFixed(2),
    reportData.value.totaux.budget_previsionnel - reportData.value.totaux.budget_reel
  ])

  // Convert to CSV
  const csv = rows.map(row => row.join(',')).join('\n')

  // Download
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' })
  const link = document.createElement('a')
  const url = URL.createObjectURL(blob)
  link.setAttribute('href', url)
  link.setAttribute('download', `rapport_${reportData.value.projet.nom}_${new Date().toISOString().split('T')[0]}.csv`)
  link.style.visibility = 'hidden'
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

const exportPDF = () => {
  if (!reportData.value) {
    alert('Aucune donnée à exporter. Veuillez sélectionner un projet.')
    return
  }

  try {
    console.log('Starting PDF export...')

    // Create new PDF document (jsPDF already imported at top)
    const doc = new jsPDF()
    console.log('PDF doc created')
    console.log('doc.autoTable available:', typeof doc.autoTable)

  // Title
  doc.setFontSize(18)
  doc.setFont('helvetica', 'bold')
  doc.text('Rapport Financier Détaillé', 14, 20)

    // Project Info
    doc.setFontSize(12)
    doc.setFont('helvetica', 'normal')
    doc.text(`Projet: ${reportData.value.projet.nom || ''}`, 14, 30)

    const budgetProjet = reportData.value.projet.budget || 0
    const budgetFormatted = new Intl.NumberFormat('fr-FR').format(budgetProjet) + ' Ar'
    doc.text(`Budget Projet: ${budgetFormatted}`, 14, 37)

    // Summary Section
    doc.setFontSize(14)
    doc.setFont('helvetica', 'bold')
    doc.text('Résumé Financier', 14, 47)

    // Helper function for formatting numbers in PDF
    const formatNum = (num) => {
      if (num === null || num === undefined) return '0 Ar'
      return new Intl.NumberFormat('fr-FR').format(num) + ' Ar'
    }

    doc.setFontSize(10)
    doc.setFont('helvetica', 'normal')
    let yPos = 54
    doc.text(`Budget Prévisionnel Total: ${formatNum(reportData.value.totaux.budget_previsionnel)}`, 14, yPos)
    yPos += 7
    doc.text(`Dépense Réelle Totale: ${formatNum(reportData.value.totaux.budget_reel)}`, 14, yPos)
    yPos += 7
    doc.text(`Écart Budgétaire: ${formatNum(reportData.value.totaux.ecart_budgetaire)}`, 14, yPos)
    yPos += 7
    doc.text(`Solde Restant Global: ${formatNum(reportData.value.totaux.budget_previsionnel - reportData.value.totaux.budget_reel)}`, 14, yPos)
    yPos += 7
    doc.text(`Taux d'Exécution Global: ${(reportData.value.totaux.taux_execution || 0).toFixed(2)}%`, 14, yPos)

    // Activities Table
    yPos += 12
    doc.setFontSize(14)
    doc.setFont('helvetica', 'bold')
    doc.text('Détails par Activité', 14, yPos)

    // Prepare table data
    const tableData = reportData.value.activities.map(act => {
      // Format numbers to avoid issues
      const formatNum = (num) => {
        if (num === null || num === undefined) return '0 Ar'
        return new Intl.NumberFormat('fr-FR').format(num) + ' Ar'
      }

      return [
        act.nom || '',
        formatNum(act.budget_previsionnel),
        formatNum(act.budget_reel),
        formatNum(act.ecart_budgetaire),
        `${(act.taux_execution || 0).toFixed(2)}%`,
        formatNum((act.budget_previsionnel || 0) - (act.budget_reel || 0)),
        (act.justification_documents && act.justification_documents.length > 0) ? act.justification_documents.join('\n') : ''
      ]
    })

    // Generate table using doc.autoTable (plugin extends jsPDF)
    doc.autoTable({
      startY: yPos + 5,
      head: [['Activité', 'Budget Prévu', 'Dépense Réelle', 'Écart', 'Taux (%)', 'Solde', 'Pièces Justificatives']],
      body: tableData,
      styles: {
        fontSize: 9,
        cellPadding: 3
      },
      headStyles: {
        fillColor: [102, 126, 234],
        textColor: 255,
        fontStyle: 'bold'
      },
      columnStyles: {
        0: { cellWidth: 35 }, // Activité
        1: { cellWidth: 25, halign: 'right' }, // Budget Prévu
        2: { cellWidth: 25, halign: 'right' }, // Dépense Réelle
        3: { cellWidth: 20, halign: 'right' }, // Écart
        4: { cellWidth: 15, halign: 'center' }, // Taux (%)
        5: { cellWidth: 25, halign: 'right' }, // Solde
        6: { cellWidth: 30, halign: 'left', fontStyle: 'italic' } // Pièces Justificatives
      },
      didParseCell: function(data) {
        // Color code the Écart column (index 3)
        if (data.section === 'body' && data.column.index === 3) {
          const ecart = reportData.value.activities[data.row.index].ecart_budgetaire
          if (ecart > 0) {
            data.cell.styles.textColor = [16, 185, 129] // Green
          } else if (ecart < 0) {
            data.cell.styles.textColor = [239, 68, 68] // Red
          }
        }
      }
    })

    // Footer
    const pageCount = doc.internal.getNumberOfPages()
    for (let i = 1; i <= pageCount; i++) {
      doc.setPage(i)
      doc.setFontSize(8)
      doc.setFont('helvetica', 'italic')
      doc.text(
        `Généré le ${new Date().toLocaleDateString('fr-FR')} | Page ${i} sur ${pageCount}`,
        14,
        doc.internal.pageSize.height - 10
      )
    }

    // Save PDF
    const fileName = `rapport_${reportData.value.projet.nom.replace(/\s+/g, '_')}_${new Date().toISOString().split('T')[0]}.pdf`
    console.log('Saving PDF as:', fileName)
    doc.save(fileName)
    console.log('PDF exported successfully!')

  } catch (error) {
    console.error('Error exporting PDF:', error)
    alert(`Erreur lors de l'export PDF: ${error.message}`)
  }
}

const goToDashboard = () => {
  router.push('/dashboard')
}

const goToProjects = () => {
  router.push('/projects')
}

const handleLogout = () => {
  authStore.logout()
  router.push('/login')
}

// Lifecycle
onMounted(async () => {
  await loadProjects()
})
</script>

<style scoped>
/* Reset & Base */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.dashboard-wrapper {
  display: flex;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', sans-serif;
}

/* Sidebar */
.sidebar {
  width: 110px;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px 0;
  box-shadow: 2px 0 10px rgba(0, 0, 0, 0.05);
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
  z-index: 1000;
}

.sidebar-header {
  margin-bottom: 40px;
  padding: 0 10px;
}

.sidebar-logo {
  width: 70px;
  height: 70px;
  object-fit: contain;
  border-radius: 0;
}

.sidebar-nav {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 15px;
  width: 100%;
  padding: 0 15px;
}

.nav-item {
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 12px;
  background: transparent;
  border: none;
  cursor: pointer;
  transition: all 0.3s ease;
  text-decoration: none;
  color: #94a3b8;
}

.nav-icon {
  width: 24px;
  height: 24px;
  stroke-width: 2;
}

.nav-item:hover {
  background: #f1f5f9;
  color: #667eea;
}

.nav-item.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.sidebar-footer {
  padding: 0 8px;
  width: 100%;
  margin-top: auto;
  padding-top: 20px;
  border-top: 1px solid #f1f5f9;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.logout-button {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 14px 6px;
  border-radius: 12px;
  background: #fee2e2;
  border: 2px solid #fecaca;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #dc2626;
}

.logout-icon {
  width: 24px;
  height: 24px;
  stroke-width: 2;
}

.logout-text {
  font-size: 9px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.3px;
  line-height: 1.1;
  text-align: center;
  word-break: keep-all;
  white-space: nowrap;
}

.logout-button:hover {
  background: #fecaca;
  border-color: #fca5a5;
  color: #991b1b;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(220, 38, 38, 0.2);
}

/* Main Wrapper */
.main-wrapper {
  margin-left: 110px;
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  min-width: 0;
  overflow: hidden;
}

/* Top Header */
.top-header {
  background: rgba(255, 255, 255, 0.95);
  padding: 20px 40px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-left {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 15px;
}

.menu-button {
  display: none;
  background: none;
  border: none;
  color: #1e293b;
  cursor: pointer;
  padding: 5px;
}

.menu-button svg {
  width: 28px;
  height: 28px;
}

.header-title-wrapper {
  display: flex;
  align-items: center;
  gap: 15px;
}

.header-logo-img {
  width: 50px;
  height: 50px;
  object-fit: contain;
  border-radius: 8px;
}

.page-title {
  font-size: 24px;
  font-weight: 700;
  color: #1f2937;
  margin-bottom: 4px;
}

.page-subtitle {
  font-size: 14px;
  color: #6b7280;
}

.header-center {
  flex: 0 0 auto;
  margin: 0 30px;
}

.current-date {
display: flex;
align-items: center;
gap: 10px;
padding: 10px 20px;
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
border-radius: 8px;
box-shadow: 0 2px 8px rgba(102, 126, 234, 0.2);

}

.date-icon {
width: 20px;
height: 20px;
stroke-width: 2;
color: white;
}

.date-text {
font-size: 14px;
font-weight: 600;
color: white;
text-transform: capitalize;
}
.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-info {
  text-align: right;
}

.user-name {
  display: block;
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
}

.user-role {
  display: block;
  font-size: 12px;
  color: #6b7280;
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

/* Content Area */
.content-area {
  flex: 1;
  overflow-y: auto;
  padding: 30px 40px;
}

/* Section Card */
.section-card {
  background: white;
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.title-icon {
  width: 20px;
  height: 20px;
  stroke: #667eea;
  stroke-width: 2;
}

/* Filters Container - Modern Layout */
.filters-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* Search Section - Modern Card */
.search-section {
  background: linear-gradient(135deg, rgba(255,255,255,0.95), rgba(249,250,251,0.95));
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  border: 1px solid rgba(102, 126, 234, 0.1);
}

.search-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.search-header-icon {
  width: 24px;
  height: 24px;
  stroke: #667eea;
  stroke-width: 2;
}

.search-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.search-input-wrapper {
  position: relative;
}

.filter-input {
  padding: 12px 16px;
  border: 2px solid #e5e7eb;
  border-radius: 12px;
  font-size: 14px;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.filter-input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.1);
  transform: translateY(-1px);
}

.search-input-group {
  display: flex;
  gap: 8px;
  align-items: stretch;
  position: relative;
}

.search-input {
  flex: 1;
  padding-right: 160px;
  font-size: 15px;
  font-weight: 500;
}

.search-icon-left {
  position: absolute;
  left: 12px;
  top: 50%;
  transform: translateY(-50%);
  width: 18px;
  height: 18px;
  stroke: #9ca3af;
  stroke-width: 2;
  pointer-events: none;
  z-index: 1;
}

/* Validation icons */
.validation-icon {
  position: absolute;
  right: 140px; /* Adjust based on button width */
  top: 50%;
  transform: translateY(-50%);
  width: 20px;
  height: 20px;
  stroke-width: 2.5;
  pointer-events: none;
  z-index: 1;
}

.validation-icon.valid {
  stroke: #10b981;
  animation: checkmark 0.3s ease-in-out;
}

.validation-icon.invalid {
  stroke: #ef4444;
  animation: shake 0.3s ease-in-out;
}

@keyframes checkmark {
  0% { transform: translateY(-50%) scale(0); }
  50% { transform: translateY(-50%) scale(1.2); }
  100% { transform: translateY(-50%) scale(1); }
}

@keyframes shake {
  0%, 100% { transform: translateY(-50%) translateX(0); }
  25% { transform: translateY(-50%) translateX(-5px); }
  75% { transform: translateY(-50%) translateX(5px); }
}

/* Input validation states */
.input-valid {
  border-color: #10b981 !important;
  background-color: rgba(16, 185, 129, 0.05);
}

.input-invalid {
  border-color: #ef4444 !important;
  background-color: rgba(239, 68, 68, 0.05);
}

/* Helper Messages - Modern Design */
.helper-message {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 12px;
  padding: 10px 14px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  animation: slideDown 0.3s ease-out;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.helper-icon {
  width: 18px;
  height: 18px;
  stroke-width: 2.5;
  flex-shrink: 0;
}

.error-message {
  background: rgba(239, 68, 68, 0.1);
  color: #dc2626;
  border-left: 3px solid #ef4444;
}

.error-message .helper-icon {
  stroke: #ef4444;
}

.success-message {
  background: rgba(16, 185, 129, 0.1);
  color: #059669;
  border-left: 3px solid #10b981;
}

.success-message .helper-icon {
  stroke: #10b981;
}

/* Suggestions Dropdown */
.suggestions-dropdown {
  position: absolute;
  top: calc(100% + 8px);
  left: 0;
  right: 0;
  background: white;
  border-radius: 12px;
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  border: 1px solid #e5e7eb;
  max-height: 400px;
  overflow-y: auto;
  z-index: 100;
  animation: dropdownSlide 0.2s ease-out;
}

@keyframes dropdownSlide {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.suggestions-header {
  padding: 10px 16px;
  border-bottom: 1px solid #f3f4f6;
  background: #f9fafb;
  border-radius: 12px 12px 0 0;
}

.suggestions-count {
  font-size: 12px;
  font-weight: 600;
  color: #6b7280;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.suggestion-item {
  padding: 12px 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  cursor: pointer;
  transition: all 0.2s ease;
  border-bottom: 1px solid #f3f4f6;
}

.suggestion-item:last-of-type {
  border-bottom: none;
}

.suggestion-item:hover {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.08), rgba(118, 75, 162, 0.08));
  padding-left: 20px;
}

.suggestion-content {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
}

.suggestion-icon {
  width: 18px;
  height: 18px;
  stroke: #667eea;
  stroke-width: 2;
  flex-shrink: 0;
}

.suggestion-name {
  font-size: 14px;
  font-weight: 500;
  color: #1f2937;
}

.suggestion-name mark {
  background: linear-gradient(135deg, #fef3c7, #fde68a);
  color: #92400e;
  padding: 2px 4px;
  border-radius: 3px;
  font-weight: 700;
}

.suggestion-badge {
  font-size: 11px;
  font-weight: 600;
  color: #9ca3af;
  background: #f3f4f6;
  padding: 3px 8px;
  border-radius: 6px;
}

.suggestions-footer {
  padding: 10px 16px;
  text-align: center;
  font-size: 12px;
  color: #9ca3af;
  background: #f9fafb;
  border-radius: 0 0 12px 12px;
  border-top: 1px solid #e5e7eb;
  font-weight: 500;
}

/* Custom scrollbar for suggestions */
.suggestions-dropdown::-webkit-scrollbar {
  width: 6px;
}

.suggestions-dropdown::-webkit-scrollbar-track {
  background: #f9fafb;
  border-radius: 0 12px 12px 0;
}

.suggestions-dropdown::-webkit-scrollbar-thumb {
  background: #d1d5db;
  border-radius: 3px;
}

.suggestions-dropdown::-webkit-scrollbar-thumb:hover {
  background: #9ca3af;
}

/* Modern Search Button */
.btn-search-modern {
  position: absolute;
  right: 6px;
  top: 50%;
  transform: translateY(-50%);
  padding: 10px 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  white-space: nowrap;
  box-shadow: 0 4px 6px -1px rgba(102, 126, 234, 0.4);
  display: flex;
  align-items: center;
  gap: 6px;
}

.btn-search-modern:hover:not(:disabled) {
  transform: translateY(-50%) scale(1.02);
  box-shadow: 0 6px 12px -2px rgba(102, 126, 234, 0.5);
}

.btn-search-modern:active:not(:disabled) {
  transform: translateY(-50%) scale(0.98);
}

.btn-search-modern:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  background: linear-gradient(135deg, #9ca3af 0%, #6b7280 100%);
  box-shadow: none;
}



.spinner-small {
  width: 14px;
  height: 14px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Export Section */
.export-section {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.filter-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 180px;
}

.filter-label {
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
}

.filter-select {
  padding: 10px 14px;
  border: 2px solid #e5e7eb;
  border-radius: 12px;
  font-size: 14px;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  background-color: white;
  appearance: none; /* Remove default select arrow */
  background-image: url('data:image/svg+xml;charset=US-ASCII,%3Csvg%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20width%3D%22292.4%22%20height%3D%22292.4%22%3E%3Cpath%20fill%3D%22%236B7280%22%20d%3D%22M287%20197.3l-13.9%2013.9-122.9-122.9-122.9%20122.9-13.9-13.9L145%2063.4z%22%2F%3E%3C%2Fsvg%3E'); /* Custom arrow */
  background-repeat: no-repeat;
  background-position: right 12px center;
  background-size: 12px;
}

.filter-select:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.1);
}

.export-buttons {
  display: flex;
  gap: 12px;
}

.btn-export {
  flex: 1;
  padding: 10px 16px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  transition: all 0.2s;
}

.btn-export:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-csv {
  background: #10b981;
  color: white;
}

.btn-csv:hover:not(:disabled) {
  background: #059669;
}

.btn-pdf {
  background: #ef4444;
  color: white;
}

.btn-pdf:hover:not(:disabled) {
  background: #dc2626;
}



/* Loading, Error, Info States */
.loading-container,
.error-container,
.info-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  background: white;
  border-radius: 16px;
}

.spinner {
  width: 48px;
  height: 48px;
  border: 4px solid rgba(102, 126, 234, 0.2);
  border-top-color: #667eea;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.error-message,
.info-message {
  margin-top: 16px;
  font-size: 16px;
  color: #6b7280;
}

.info-icon {
  width: 48px;
  height: 48px;
  stroke: #667eea;
  stroke-width: 2;
}

.btn-retry {
  margin-top: 16px;
  padding: 10px 24px;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-retry:hover {
  background: #5568d3;
}

/* Project Info */
.project-meta {
  display: flex;
  gap: 32px;
  font-size: 14px;
  color: #6b7280;
}

.meta-item strong {
  color: #374151;
}

/* Table Section */
.table-wrapper {
  overflow-x: auto;
}

.report-table {
  width: 100%;
  border-collapse: collapse;
}

.report-table thead {
  background: #f9fafb;
}

.report-table th {
  padding: 12px 16px;
  text-align: left;
  font-size: 12px;
  font-weight: 600;
  color: #6b7280;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  border-bottom: 2px solid #e5e7eb;
}

.report-table td {
  padding: 16px;
  border-bottom: 1px solid #e5e7eb;
  font-size: 14px;
  color: #374151;
}

.activity-name {
  font-weight: 500;
  color: #1f2937;
}

.amount {
  text-align: right;
  font-family: 'Courier New', monospace;
}

.amount.positive {
  color: #10b981;
  font-weight: 600;
}

.amount.negative {
  color: #ef4444;
  font-weight: 600;
}

.amount.neutral {
  color: #6b7280;
}

.progress-cell {
  display: flex;
  align-items: center;
  gap: 12px;
}

.progress-bar-wrapper {
  flex: 1;
  height: 8px;
  background: #e5e7eb;
  border-radius: 4px;
  overflow: hidden;
}

.progress-bar {
  height: 100%;
  transition: width 0.3s ease;
}

.progress-bar.low {
  background: #10b981;
}

.progress-bar.medium {
  background: #f59e0b;
}

.progress-bar.high {
  background: #ef4444;
}

.progress-text {
  font-size: 12px;
  font-weight: 600;
  color: #6b7280;
  min-width: 50px;
  text-align: right;
}

.btn-details {
  padding: 8px;
  background: rgba(102, 126, 234, 0.1);
  border: none;
  border-radius: 6px;
  color: #667eea;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.btn-details:hover {
  background: rgba(102, 126, 234, 0.2);
}

.btn-details svg {
  width: 18px;
  height: 18px;
  stroke-width: 2;
}

.no-data {
  text-align: center;
  color: #9ca3af;
  font-style: italic;
  padding: 40px !important;
}

/* Totals Section */
.totals-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 16px;
}

.total-card {
  padding: 20px;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.total-card.primary {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.1), rgba(37, 99, 235, 0.1));
  border: 1px solid rgba(59, 130, 246, 0.3);
}

.total-card.danger {
  background: linear-gradient(135deg, rgba(239, 68, 68, 0.1), rgba(220, 38, 38, 0.1));
  border: 1px solid rgba(239, 68, 68, 0.3);
}

.total-card.positive {
  background: linear-gradient(135deg, rgba(16, 185, 129, 0.1), rgba(5, 150, 105, 0.1));
  border: 1px solid rgba(16, 185, 129, 0.3);
}

.total-card.negative {
  background: linear-gradient(135deg, rgba(239, 68, 68, 0.1), rgba(220, 38, 38, 0.1));
  border: 1px solid rgba(239, 68, 68, 0.3);
}

.total-card.neutral {
  background: linear-gradient(135deg, rgba(107, 114, 128, 0.1), rgba(75, 85, 99, 0.1));
  border: 1px solid rgba(107, 114, 128, 0.3);
}

.total-card.info {
  background: linear-gradient(135deg, rgba(168, 85, 247, 0.1), rgba(147, 51, 234, 0.1));
  border: 1px solid rgba(168, 85, 247, 0.3);
}

.total-card.warning {
  background: linear-gradient(135deg, rgba(245, 158, 11, 0.1), rgba(217, 119, 6, 0.1));
  border: 1px solid rgba(245, 158, 11, 0.3);
}

.total-label {
  font-size: 13px;
  font-weight: 500;
  color: #6b7280;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.total-value {
  font-size: 24px;
  font-weight: 700;
  color: #1f2937;
}

/* Responsive */
@media (max-width: 1200px) {
  .filters-grid {
    grid-template-columns: 1fr 1fr;
  }

  .export-buttons {
    grid-column: 1 / -1;
  }
}

@media (max-width: 1024px) {
  .sidebar {
    width: 80px;
  }
  .main-wrapper {
    margin-left: 80px;
  }
  .sidebar-logo {
    width: 50px;
    height: 50px;
  }
  .logout-text {
    display: none;
  }
}

@media (max-width: 768px) {
  .sidebar {
    transform: translateX(-100%);
    transition: transform 0.3s ease;
    width: 240px;
    align-items: flex-start;
    padding: 20px;
  }

  .sidebar.active {
    transform: translateX(0);
  }

  .main-wrapper {
    margin-left: 0;
  }

  .menu-button {
    display: block;
  }

  .top-header {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }

  .filters-grid {
    grid-template-columns: 1fr;
  }

  .totals-grid {
    grid-template-columns: 1fr;
  }
}
</style>




<style scoped>
.btn-export .btn-icon, .btn-primary .btn-icon {
  width: 18px;
  height: 18px;
  background: transparent;
  box-shadow: none;
  border: none;
}
</style>

