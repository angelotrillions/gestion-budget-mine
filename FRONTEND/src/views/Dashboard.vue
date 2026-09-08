<template>
<div class="dashboard-wrapper">
<!-- Sidebar -->
<aside class="sidebar" :class="{ 'active': sidebarActive }">
<div class="sidebar-header">
<img src="/logo.png" alt="CEDII Logo" class="sidebar-logo" />
</div>
<nav class="sidebar-nav">
<a href="#" class="nav-item active" title="Dashboard">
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
<a href="#" class="nav-item" @click.prevent="goToReports" title="Rapports Détaillés">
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
<h2 class="page-title">Tableau de Bord</h2>
<p class="page-subtitle">Gestion de Budget et Suivi de Projet - Zara CEDII</p>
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
<div class="user-avatar" @click="triggerAvatarUpload" title="Changer l'avatar">
  <img v-if="authStore.user?.avatar_url" :src="`http://localhost:5000${authStore.user.avatar_url}`" alt="Avatar" class="avatar-img" />
  <span v-else>{{ getUserInitials() }}</span>
  <input type="file" ref="avatarInput" @change="onAvatarChange" accept="image/*" style="display: none;" />
</div>
</div>
</header>

<!-- Main Content Area -->
<main class="content-area">
<!-- Loading State -->
<div v-if="loading" class="loading-container">
<div class="spinner"></div>
<p>Chargement des données...</p>
</div>

<!-- Error State -->
<div v-else-if="error" class="error-container">
<p class="error-message">{{ error }}</p>
<button @click="loadDashboardData" class="btn-retry">Réessayer</button>
</div>

<!-- Dashboard Content -->
<div v-else class="dashboard-content">
<!-- ÉTAPE 1: Vue d'ensemble du Budget -->
<div class="section-card budget-overview">
<h3 class="section-title">
<svg class="title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
<line x1="12" y1="1" x2="12" y2="23"></line>
<path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path>
</svg>
Vue d'ensemble du Budget
</h3>

<div class="budget-stats-grid">
<div class="flip-card budget-stat-card primary">
  <div class="flip-card-inner">
    <div class="flip-card-front">
      <span class="stat-label">Total Alloué</span>
    </div>
    <div class="flip-card-back">
      <span class="stat-value" :title="formatCurrency(budgetOverview.budgetTotal)">
        {{ formatLargeCurrency(budgetOverview.budgetTotal) }}
      </span>
    </div>
  </div>
</div>
<div class="budget-stat-card danger">
<span class="stat-label">Montant Dépensé</span>
<span class="stat-value">{{ formatCurrency(budgetOverview.montantDepense) }}</span>
</div>
<div class="budget-stat-card success">
<span class="stat-label">Budget Restant</span>
<span class="stat-value">{{ formatCurrency(budgetOverview.budgetRestant) }}</span>
</div>
</div>
</div>

<!-- ÉTAPE 2: Reporting avancé / Graphiques -->
          <div class="section-card">
            <h3 class="section-title">
              <svg class="title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <line x1="18" y1="20" x2="18" y2="10"></line>
                <line x1="12" y1="20" x2="12" y2="4"></line>
                <line x1="6" y1="20" x2="6" y2="14"></line>
              </svg>
              Reporting Avancé & Graphiques
            </h3>

            <!-- Filter controls for Reporting Avancé -->
            <div class="filter-controls-reporting">
              <div class="filter-group">
                <label for="projetTypeFilter">Filtrer par Type:</label>
                <select id="projetTypeFilter" v-model="selectedProjetTypeFilter" class="filter-select">
                  <option value="">Tous les Types</option>
                  <option v-for="type in projectTypes" :key="type" :value="type">{{ type }}</option>
                </select>
              </div>
              <div class="filter-group">
                <label for="projetStatusFilter">Filtrer par Statut:</label>
                <select id="projetStatusFilter" v-model="selectedProjetStatusFilter" class="filter-select">
                  <option value="">Tous les Statuts</option>
                  <option v-for="(label, value) in statusMap" :key="value" :value="value">{{ label }}</option>
                </select>
              </div>
            </div>

            <!-- Grid for charts -->
            <div class="charts-grid">
              <div class="chart-wrapper">
                <BudgetPieChart :data="filteredChartDataForPieChart" title="Répartition Budget par Projet" />
              </div>
            </div>

            <!-- Bar Chart -->
            <div class="chart-wrapper" v-if="filteredChartDataForBarChart.length > 0" style="margin-top: 24px;">
              <h4 class="subsection-title">Comparaison Budget par Projet</h4>
              <BudgetEvolutionChart :data="filteredChartDataForBarChart" :options="barChartOptions" />
            </div>

<!-- Tableau détaillé -->
<div class="table-responsive" style="margin-top: 32px;">
<h4 class="subsection-title">Détails par Projet</h4>
<table class="data-table" v-if="chartDataForBarChart.length > 0">
<thead>
<tr>
<th>Projet</th>
<th>Budget Alloué</th>
<th>Budget Prévu</th>
<th>Dépensé</th>
<th>Restant</th>
<th>Taux Exécution</th>
</tr>
</thead>
<tbody>
<tr v-for="projet in chartDataForBarChart" :key="projet.id">
<td class="project-name">{{ projet.nom }}</td>
<td>{{ formatCurrency(projet.budget) }}</td>
<td>{{ formatCurrency(projet.prev) }}</td>
<td class="text-danger">{{ formatCurrency(projet.ecart) }}</td>
<td class="text-success">{{ formatCurrency(projet.reel) }}</td>
<td>
<div class="progress-mini">
<div class="progress-mini-bar" :class="getProgressColorClass(projet.taux_execution)" :style="{ width: `${Math.min(projet.taux_execution, 100)}%` }"></div>
</div>
<span class="progress-text" :class="getProgressColorClass(projet.taux_execution)">{{ projet.taux_execution }}%</span>
</td>
</tr>
</tbody>
</table>
<div v-else class="empty-state">
<p>Aucun projet disponible</p>
</div>
</div>
</div>
<!-- STEP 3: Detailed Resources -->
<div class="section-card">
<h3 class="section-title">
<svg class="title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
<rect x="2" y="7" width="20" height="14" rx="2" ry="2"></rect>
<path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"></path>
</svg>
Ressources Détaillées
</h3>

<div class="filter-group" style="margin-bottom: 20px;">
  <label for="ressourceStatusFilter">Filtrer par Statut:</label>
  <select id="ressourceStatusFilter" v-model="selectedRessourceStatusFilter" class="filter-select">
    <option v-for="(label, value) in ressourceStatusFilterOptions" :key="value" :value="value">{{ label }}</option>
  </select>
</div>

<div class="table-responsive">
<table class="data-table" v-if="filteredDetailedRessources.length > 0">
<thead>
<tr>
<th>Type</th>
<th>Désignation</th>
<th>Projet</th>
<th>Activité</th>
<th>Qté Prévue</th>
<th>Qté Réelle</th>
<th>Prix Unit.</th>
<th>Total Prévu</th>
<th>Total Réel</th>
<th>Date Demande</th>
<th>Statut</th>
</tr>
</thead>
<tbody>
<tr v-for="ress in filteredDetailedRessources" :key="ress.id" :ref="el => { if (el) ressourceElements[ress.id] = el }">
<td>
<span class="type-ressource-badge" :class="getTypeRessourceClass(ress.type_ressource)">
<svg class="type-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
<path v-if="ress.type_ressource === 'HUMAINE'" d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
<circle v-if="ress.type_ressource === 'HUMAINE'" cx="12" cy="7" r="4"></circle>
<rect v-if="ress.type_ressource === 'MATERIELLE'" x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
<line v-if="ress.type_ressource === 'FINANCIERE'" x1="12" y1="1" x2="12" y2="23"></line>
<path v-if="ress.type_ressource === 'FINANCIERE'" d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path>
</svg>
{{ formatTypeRessource(ress.type_ressource) }}
</span>
</td>
<td class="resource-name">{{ ress.designation }}</td>
<td>{{ ress.nom_projet }}</td>
<td>{{ ress.nom_activite }}</td>
<td class="text-center">{{ ress.quant_prev || 0 }}</td>
<td class="text-center">
<span class="badge-real">{{ ress.computed_qte_reelle }}</span>
</td>
<td>{{ formatCurrency(ress.prix_unitaire_prev) }}</td>
<td class="text-primary">{{ formatCurrency(ress.prix_total_prev) }}</td>
<td :class="{ 'text-danger': ress.is_overrun }">
  {{ formatCurrency(ress.computed_total_reel) }}
</td>
<td>{{ ress.date_creation || '-' }}</td>
<td>
<span class="status-badge" :class="getStatusClass(ress.computed_statut)">
{{ formatStatutName(ress.computed_statut) }}
</span>
</td>
</tr>
</tbody>
</table>
<div v-else class="empty-state">
<p>Aucune demande de ressource</p>
</div>
</div>
</div>

<!-- ÉTAPE 4: Alertes / Notifications -->
<div class="section-card">
<h3 class="section-title">
<svg class="title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path>
<line x1="12" y1="9" x2="12" y2="13"></line>
<line x1="12" y1="17" x2="12.01" y2="17"></line>
</svg>
Alertes & Notifications
</h3>

<div class="alerts-grid" v-if="notificationStore.totalAlertsCount > 0">
<!-- Pending Requests -->
<div class="enhanced-alert warning" v-show="notificationStore.pendingRequestsAlerts.length > 0">
    <div class="enhanced-alert-header">
        <svg class="enhanced-alert-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M9 11l3 3L22 4"></path>
            <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"></path>
        </svg>
        <div class="enhanced-alert-title">
            <span class="alert-severity">DEMANDES EN ATTENTE</span>
            <span class="alert-count-badge">{{ notificationStore.pendingRequestsAlerts.length > 0 ? notificationStore.pendingRequestsAlerts[0].count : 0 }}</span>
        </div>
    </div>
    <div class="enhanced-alert-body">
        <div class="enhanced-alert-summary">
            <svg class="summary-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path d="M9 11l3 3L22 4"></path>
            </svg>
            <span v-if="notificationStore.pendingRequestsAlerts.length > 0">{{ notificationStore.pendingRequestsAlerts[0].message }}</span>
        </div>
    </div>
</div>

<!-- Budget Overrun -->
<div class="enhanced-alert danger" v-show="notificationStore.budgetOverrunAlerts.length > 0">
    <div class="enhanced-alert-header">
        <svg class="enhanced-alert-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <line x1="12" y1="1" x2="12" y2="23"></line>
            <path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path>
        </svg>
        <div class="enhanced-alert-title">
            <span class="alert-severity">DÉPASSEMENT BUDGET</span>
            <span class="alert-count-badge">{{ notificationStore.budgetOverrunAlerts.length }}</span>
        </div>
    </div>
    <div class="enhanced-alert-body">
        <div v-for="alerte in notificationStore.budgetOverrunAlerts" :key="alerte.id" class="enhanced-alert-item">
            <svg class="item-icon" viewBox="0 0 24 24" fill="currentColor">
                <circle cx="12" cy="12" r="10"/>
            </svg>
            <div class="item-content">
                <strong>Attention:</strong>
                <span>{{ alerte.message }}</span>
            </div>
        </div>
    </div>
</div>
</div>

<!-- No Alerts Default Message -->
<div class="empty-state success-state" v-if="notificationStore.totalAlertsCount === 0">
    <svg class="success-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
        <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
        <polyline points="22 4 12 14.01 9 11.01"></polyline>
    </svg>
    <p>Aucune alerte en cours</p>
</div>
</div>

<!-- ÉTAPE 5: Audit / Historique des actions -->
<div class="section-card">
<h3 class="section-title">
<svg class="title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
<polyline points="14 2 14 8 20 8"></polyline>
<line x1="16" y1="13" x2="8" y2="13"></line>
<line x1="16" y1="17" x2="8" y2="17"></line>
<polyline points="10 9 9 9 8 9"></polyline>
</svg>
Historique des Actions
</h3>

<!-- Barre de recherche et filtres -->
<div class="history-controls">
  <div class="search-bar-wrapper">
    <div class="search-bar-refined">
      <svg class="search-icon-small" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
        <circle cx="11" cy="11" r="8"></circle>
        <path d="m21 21-4.35-4.35"></path>
      </svg>
      <input
        type="text"
        v-model="searchQuery"
        placeholder="Rechercher une action, activité..."
        class="search-input-refined"
        @input="debouncedSearch"
      >
    </div>
  </div>
  
  <div class="filter-group">
    <select v-model="selectedTypeFilter" @change="filterHistorique" class="filter-select mini">
      <option value="">Tous les Types</option>
      <option value="ENTREE">Entrée</option>
      <option value="SORTIE">Sortie</option>
    </select>
  </div>

  <div class="filter-group">
    <select v-model="selectedProjectHistoryFilter" @change="filterHistorique" class="filter-select mini">
      <option value="">Tous les Projets</option>
      <option v-for="proj in uniqueProjectsInHistory" :key="proj" :value="proj">{{ proj }}</option>
    </select>
  </div>

  <button v-if="searchQuery || selectedTypeFilter || selectedProjectHistoryFilter" @click="clearSearch" class="btn-clear-filters">
    Réinitialiser
  </button>
</div>

<div class="table-responsive">
<table class="data-table" v-if="historique.length > 0">
<thead>
<tr>
<th>Date</th>
<th>Action</th>
<th>Type</th>
<th>Projet / Activité</th>
<th>Catégorie</th>
<th>Montant</th>
</tr>
</thead>
<tbody>
<tr v-for="action in historique.slice(0, 15)" :key="action.id">
<td>{{ formatDate(action.date) }}</td>
<td class="action-name">{{ action.nom || 'N/A' }}</td>
<td>
<span class="type-badge" :class="action.type === 'ENTREE' ? 'type-entree' : 'type-sortie'">
{{ action.type }}
</span>
</td>
<td>
  <div class="history-project">{{ action.nom_projet }}</div>
  <div class="history-activity">{{ action.nom_activite }}</div>
</td>
<td>{{ action.categorie || '-' }}</td>
<td :class="action.type === 'ENTREE' ? 'text-success' : 'text-danger'">
<strong style="font-weight: 800;">{{ formatCurrency(action.montant) }}</strong>
</td>
</tr>
</tbody>
</table>
<div v-else class="empty-state">
<p>Aucune action enregistrée</p>
</div>
</div>
</div>

<!-- ÉTAPE 6: Projets et Activités en cours -->
<div class="projects-activities-grid">
<div class="section-card">
<h3 class="section-title">
<svg class="title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
<path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path>
</svg>
Projets Actifs
</h3>

<div class="table-responsive">
<table class="data-table" v-if="projetsActifs.length > 0">
<thead>
<tr>
<th>Projet</th>
<th>Budget Alloué</th>
<th>Statut</th>
</tr>
</thead>
<tbody>
<tr v-for="projet in projetsActifs" :key="projet.id">
<td class="project-name">{{ projet.nom }}</td>
<td>{{ formatCurrency(projet.budget) }}</td>
<td>
<span class="status-badge" :class="getStatusClass(projet.statut)">
{{ formatStatutName(projet.statut) }}
</span>
</td>
</tr>
</tbody>
</table>
<div v-else class="empty-state">
<p>Aucun projet actif</p>
</div>
</div>
</div>

<div class="section-card">
<h3 class="section-title">
<svg class="title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
</svg>
Activités en Cours
</h3>

<div class="table-responsive">
<table class="data-table" v-if="activitesEnCours.length > 0">
<thead>
<tr>
<th>Activité</th>
<th>Projet</th>
<th>Budget Restant</th>
<th>Statut</th>
</tr>
</thead>
<tbody>
<tr v-for="activite in activitesEnCours" :key="activite.id">
<td class="action-name">{{ activite.nom }}</td>
<td>{{ activite.nom_projet }}</td>
<td class="text-success">{{ formatCurrency(activite.reel) }}</td>
<td>
<span class="status-badge" :class="getStatusClass(activite.statut)">
{{ formatStatutName(activite.statut) }}
</span>
</td>
</tr>
</tbody>
</table>
<div v-else class="empty-state">
<p>Aucune activité en cours</p>
</div>
</div>
</div>
</div>

<!-- ÉTAPE 7: Écart Budgétaire / KPI principaux -->
<div class="section-card kpi-section">
<h3 class="section-title">
<svg class="title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
<line x1="12" y1="20" x2="12" y2="10"></line>
<line x1="18" y1="20" x2="18" y2="4"></line>
<line x1="6" y1="20" x2="6" y2="16"></line>
</svg>
KPI & Écart Budgétaire
</h3>

<div class="kpi-grid">
  <div class="kpi-card-refined">
    <div class="kpi-content-top">
      <div class="kpi-icon-wrapper blue">
        <svg class="kpi-icon-new" viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <circle cx="12" cy="12" r="10"></circle>
          <polyline points="12 6 12 12 16 14"></polyline>
        </svg>
      </div>
      <div class="kpi-data-main">
        <span class="kpi-label-new">Écart Budgétaire Global</span>
        <div class="kpi-value-new" :class="kpiData.ecartGlobal >= 0 ? 'text-success' : 'text-danger'">
          {{ formatCurrency(Math.abs(kpiData.ecartGlobal)) }}
        </div>
      </div>
    </div>
    <div class="kpi-footer-new">
      <span class="kpi-subtitle-new">{{ kpiData.ecartGlobal >= 0 ? 'Économies réalisées' : 'Dépassement budgétaire' }}</span>
    </div>
  </div>

  <div class="kpi-card-refined">
    <div class="kpi-content-top">
      <div class="kpi-icon-wrapper orange">
        <svg class="kpi-icon-new" viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
          <polyline points="22 4 12 14.01 9 11.01"></polyline>
        </svg>
      </div>
      <div class="kpi-data-main">
        <span class="kpi-label-new">Taux d'Exécution Global</span>
        <div class="kpi-value-new primary">{{ kpiData.tauxExecutionGlobal }}%</div>
      </div>
    </div>
    <div class="kpi-progress-compact">
      <div class="progress-bar-thin">
        <div class="progress-fill-thin" :style="{ width: `${kpiData.tauxExecutionGlobal}%` }"></div>
      </div>
    </div>
  </div>

  <div class="kpi-card-refined">
    <div class="kpi-content-top">
      <div class="kpi-icon-wrapper green">
        <svg class="kpi-icon-new" viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <line x1="12" y1="1" x2="12" y2="23"></line>
          <path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path>
        </svg>
      </div>
      <div class="kpi-data-main">
        <span class="kpi-label-new">Budget Moyen par Projet</span>
        <div class="kpi-value-new">{{ formatCurrency(kpiData.budgetMoyen) }}</div>
      </div>
    </div>
    <div class="kpi-footer-new">
      <span class="kpi-subtitle-new">Sur {{ kpiData.nbProjets }} projet(s)</span>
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
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useNotificationStore } from '@/stores/notifications'
import { dashboardAPI } from '@/api/dashboard'
import { actionsAPI } from '@/api/actions'
import BudgetPieChart from '@/components/BudgetPieChart.vue'
import BudgetEvolutionChart from '@/components/BudgetEvolutionChart.vue' // Added this import

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const notificationStore = useNotificationStore()

const sidebarActive = ref(false)
const toggleSidebar = () => {
  sidebarActive.value = !sidebarActive.value
}

const avatarInput = ref(null)
const triggerAvatarUpload = () => {
  if (avatarInput.value) {
    avatarInput.value.click()
  }
}
const onAvatarChange = async (event) => {
  const file = event.target.files[0]
  if (file) {
    try {
      await authStore.updateAvatar(file)
      notificationStore.success('Avatar mis à jour avec succès')
    } catch (err) {
      notificationStore.error('Erreur lors de la mise à jour de l\'avatar')
    }
  }
}

const loading = ref(true)
const error = ref(null)

const ressourceElements = ref({});

// STEP 1: Budget Overview
const budgetOverview = ref({
budgetTotal: 0,
montantDepense: 0,
budgetRestant: 0,
totalActions: 0 // Added this
})

// STEP 2: Project Comparison
const projectsComparatif = ref([])

// STEP 5: History
const historique = ref([])
const historiqueOriginal = ref([]) // Original data
const searchQuery = ref('')
const selectedTypeFilter = ref('') // New filter
const selectedProjectHistoryFilter = ref('') // New filter
const availableUsers = ref([]) // List of users for filters

const uniqueProjectsInHistory = computed(() => {
  const projects = historiqueOriginal.value.map(h => h.nom_projet).filter(p => p && p !== 'N/A')
  return [...new Set(projects)].sort()
})

let searchTimeout = null;

function debouncedSearch() {
  // Search bar Debouncing: Prevents excessive API calls by waiting for 300ms of inactivity
  if (searchTimeout) clearTimeout(searchTimeout);
  searchTimeout = setTimeout(() => {
    loadHistorique();
  }, 300);
}

// Function to load history
async function loadHistorique() {
try {
console.log('📡 Fetching History...')
const historyRes = await dashboardAPI.getHistory({
  search: searchQuery.value.trim()
})
console.log('✅ History Response status:', historyRes.status)

if (!historyRes.data || !historyRes.data.actions) {
  console.warn('⚠️ No actions found in history data')
  historique.value = []
  historiqueOriginal.value = []
  return
}

const actions = (historyRes.data.actions || []).map(h => ({
id: h.id,
nom: h.action,
date: h.date,
utilisateur_nom: h.utilisateur,
utilisateur_id: h.utilisateur_id,
type: h.type,
categorie: h.categorie,
montant: h.montant,
nom_activite: h.nom_activite,
nom_projet: h.nom_projet // Added this
}))

historiqueOriginal.value = actions
filterHistorique() // Call filter to apply initial filters if any
console.log('✅ History processed:', actions.length, 'items')
} catch (err) {
console.error('❌ Erreur chargement historique:', err)
historique.value = []
historiqueOriginal.value = []
}
}

// Multi-criteria filtering for 'Historique des Actions'
// Filters the history list based on search query, action type, and project name
function filterHistorique() {
const query = searchQuery.value.toLowerCase().trim()
const type = selectedTypeFilter.value
const project = selectedProjectHistoryFilter.value

historique.value = historiqueOriginal.value.filter(h => {
  const matchesQuery = !query || (
    (h.nom && h.nom.toLowerCase().includes(query)) ||
    (h.nom_activite && h.nom_activite.toLowerCase().includes(query)) ||
    (h.categorie && h.categorie.toLowerCase().includes(query)) ||
    (h.type && h.type.toLowerCase().includes(query)) ||
    (h.utilisateur_nom && h.utilisateur_nom.toLowerCase().includes(query))
  )
  const matchesType = !type || h.type === type
  const matchesProject = !project || h.nom_projet === project

  return matchesQuery && matchesType && matchesProject
})
}

// Function to clear search
function clearSearch() {
searchQuery.value = ''
selectedTypeFilter.value = ''
selectedProjectHistoryFilter.value = ''
filterHistorique()
}

// ÉTAPE 6: Projets et Activités
const projetsActifs = ref([])
const activitesEnCours = ref([])

// Filter states for projects comparatif
const projectTypes = ['Interne', 'Financement']
const selectedProjetTypeFilter = ref(''); // New filter ref
const selectedProjetStatusFilter = ref(''); // New filter ref


// Correctly map raw backend status values to user-friendly display names
const statusMap = {
  'Nouveau': 'Nouveau', // Assuming 'Nouveau' is also a valid backend status
  'EN_COURS': 'En Cours',
  'EN_ATTENTE': 'En Attente',
  'TERMINE': 'Terminé',
  'SUSPENDU': 'Suspendu',
  'ANNULE': 'Annulé'
}

// Computed property for projects for the chart
const filteredProjects = computed(() => {
    return projectsComparatif.value.filter(p => {
        const projectName = p.nom;
        const projectBudget = p.budget;

        // Data cleaning: exclude projects with invalid names (e.g., '/', empty)
        const isValidName = projectName && projectName.trim() !== '/' && projectName.trim() !== '';
        
        // Show all projects that have a budget allocated
        const hasBudget = projectBudget !== null && projectBudget !== undefined && projectBudget > 0;

        return isValidName && hasBudget;
    })
})

const filteredChartDataForPieChart = computed(() => {
    const filtered = filteredProjects.value;
    const totalBudget = filtered.reduce((sum, p) => sum + p.budget, 0);

    return filtered.map(p => ({
        id: p.id,
        nom: p.nom,
        value: p.budget,
        percentage: totalBudget > 0 ? ((p.budget / totalBudget) * 100).toFixed(1) : 0,
        type: p.type,
        statut: p.statut
    }));
});

const filteredChartDataForBarChart = computed(() => {
    const filtered = filteredProjects.value;
    // Top 5 Sorting Logic:
    // 1. Sorts all projects by 'budget' (allocated amount) in descending order.
    // 2. Extracts exactly the Top 5 projects for the comparison bar chart.
    return [...filtered]
        .sort((a, b) => b.budget - a.budget)
        .slice(0, 5);
});

// Define the missing reference used in the detailed project table template
const chartDataForBarChart = computed(() => {
    return filteredProjects.value;
});

const barChartOptions = computed(() => ({
  responsive: true,
  maintainAspectRatio: false,
  layout: {
    padding: {
      left: 140, // Increased to 140px to ensure very large numbers (e.g. 500 000 000 000 Ar) are not cut off
      right: 40,
      top: 10,
      bottom: 10
    }
  },
  plugins: {
    legend: {
      position: 'top',
    },
    tooltip: {
      callbacks: {
        label: function(context) {
          let label = context.dataset.label || '';
          if (label) {
            label += ': ';
          }
          if (context.parsed.y !== null) {
            label += formatCurrency(context.parsed.y);
          }
          return label;
        }
      }
    }
  },
  scales: {
    y: {
      beginAtZero: true,
      min: 0, // Prevent negative values on the axis scale
      ticks: {
        padding: 15,
        callback: function(value) {
          // Y-Axis Full Currency Formatting:
          // Uses Intl.NumberFormat to display the complete numeric value with 'Ar' suffix.
          // This avoids abbreviations like 'B Ar' or 'M Ar' for better financial clarity.
          return new Intl.NumberFormat('fr-MG', {
            style: 'decimal',
            minimumFractionDigits: 0,
            maximumFractionDigits: 0,
            useGrouping: true
          }).format(value) + ' Ar';
        }
      }
    },
    x: {
      ticks: {
        maxRotation: 0,
        autoSkip: false
      }
    }
  }
}));

// ÉTAPE 7: KPI
const kpiData = ref({
ecartGlobal: 0,
tauxExecutionGlobal: 0,
budgetMoyen: 0,
nbProjets: 0
})

const detailedRessources = computed(() => {
  try {
    if (!notificationStore || !notificationStore.detailedRessources) return [];
    // Simply return the store data (already enriched in loadDashboardData)
    return notificationStore.detailedRessources;
  } catch (e) {
    console.error('❌ Erreur dans detailedRessources proxy:', e);
    return [];
  }
});

// New ref and computed property for resource status filtering
const selectedRessourceStatusFilter = ref(''); // '' means "All statuses"
const ressourceStatusFilterOptions = {
  '': 'Tous les statuts',
  'APPROVED': 'Approuvé',
  'REJECTED': 'Rejeté'
};
const filteredDetailedRessources = computed(() => {
  if (!selectedRessourceStatusFilter.value) {
    return detailedRessources.value; // No filter selected, return all
  }
  return detailedRessources.value.filter(ress => {
    // Only filter if the resource has a status matching the filter
    return ress.computed_statut === selectedRessourceStatusFilter.value;
  });
});


onMounted(async () => {
  try {
    if (!authStore.role && authStore.isAuthenticated) {
      console.log('Fetching user role...')
      await authStore.fetchMyRole();
    }
    console.log('Triggering loadDashboardData...')
    await loadDashboardData();
    
    // Check for hash on initial load
    if (route.hash) {
      scrollToRessource(route.hash);
    }
  } catch (e) {
    console.error('Fatal error in Dashboard onMounted:', e);
    loading.value = false;
    error.value = 'Une erreur inattendue est survenue.';
  }
});

function handleNotificationClick(alert) {
  notificationStore.close();
  if (alert.ressourceId) {
    router.push({ name: 'dashboard', hash: `#ressource-${alert.ressourceId}` });
  }
}

function scrollToRessource(hash) {
  const ressourceId = hash.replace('#ressource-', '');
  const element = ressourceElements.value[ressourceId];
  if (element) {
    element.scrollIntoView({ behavior: 'smooth', block: 'center' });
    element.classList.add('highlight');
    setTimeout(() => {
      element.classList.remove('highlight');
    }, 2000);
  }
}

watch(() => route.hash, (newHash) => {
  if (newHash) {
    scrollToRessource(newHash);
  }
});

// Watch for project filters to trigger reload
watch([selectedProjetTypeFilter, selectedProjetStatusFilter], () => {
  console.log('🔄 Project filters changed, reloading reports...')
  loadDashboardData()
})

async function loadDashboardData() {
loading.value = true
error.value = null

try {
console.log('🔄 DEBUT: Chargement Dashboard...')

const reportFilters = {
  type: selectedProjetTypeFilter.value,
  statut: selectedProjetStatusFilter.value
}

// Load all data in parallel with individual error handling
console.log('📡 Calling APIs...')
const [overviewRes, reportsRes, ressourcesRes, alertsRes, activeRes, kpiRes, usersRes] = await Promise.allSettled([
dashboardAPI.getOverview(),
dashboardAPI.getReports(reportFilters),
dashboardAPI.getRessources(),
dashboardAPI.getAlerts(),
dashboardAPI.getActive(),
dashboardAPI.getKPI(),
dashboardAPI.getHistoryUsers()
])

// Log results
console.log('📊 Overview:', overviewRes.status)
console.log('📈 Reports:', reportsRes.status)
console.log('📦 Ressources:', ressourcesRes.status)
console.log('⚠️ Alerts:', alertsRes.status)
console.log('🔵 Active:', activeRes.status)
console.log('📉 KPI:', kpiRes.status)
console.log('👥 Users:', usersRes.status)

// Helper to extract data or return empty object
const getData = (result, defaultValue = {}) => {
if (result.status === 'fulfilled') {
return result.value
} else {
console.error('❌ API Error:', result.reason)
return { data: defaultValue }
}
}

// Extract data with error handling
const overview = getData(overviewRes, { budget_total: 0, montant_depense: 0, budget_restant: 0, taux_execution: 0 })
const reports = getData(reportsRes, { comparatif: [] })
const ressourcesData = getData(ressourcesRes, { ressources: [] })
const alerts = getData(alertsRes, { alertes: [], demandes_en_attente: 0 })
const active = getData(activeRes, { projets: [], activites: [] })
const kpi = getData(kpiRes, { ecart_budgetaire: 0, taux_execution_global: 0, budget_moyen: 0, nb_projets: 0 })
const users = getData(usersRes, { users: [] })

// STEP 1: Budget Overview
console.log('Processing Overview...')
try {
const d = overview.data || {}
budgetOverview.value = {
budgetTotal: d.budget_total || 0,
montantDepense: d.montant_depense || 0,
budgetRestant: d.budget_restant || 0,
totalActions: d.total_actions || 0 // Added this
}
} catch (e) { console.error('Error in Overview processing:', e) }

// STEP 2: Project Comparison and charts
console.log('Processing Reports...')
try {
const d = reports.data || {}
projectsComparatif.value = (d.comparatif || []).map(p => ({
id: p.id,
nom: p.projet,
budget: p.alloue,
prev: p.alloue,
ecart: p.depense,
reel: p.restant,
taux_execution: p.taux,
type: p.type,
statut: p.statut
}))
} catch (e) { console.error('Error in Reports processing:', e) }

// STEP 5: History - Load user list
console.log('Processing Users and History...')
try {
const d = users.data || {}
availableUsers.value = d.users || []
await loadHistorique()
} catch (e) { console.error('Error in History processing:', e) }

// Update notification store - Initial data
console.log('Initial Store Synchronization...')
try {
  const a = alerts.data || {}
  notificationStore.updatePendingDemandesCount(a.demandes_en_attente || 0);
  notificationStore.updateProjectAlerts(a.alertes || []);
} catch (e) { console.error('Error in Notification Store update:', e) }


// STEP 6: Ongoing Projects & Activities
console.log('Processing Active Projects/Activities...')
try {
const d = active.data || {}
projetsActifs.value = (d.projets || []).map(p => ({
id: p.id,
nom: p.nom,
statut: p.statut,
budget: p.budget // Matches the updated API field name
}))

activitesEnCours.value = (d.activites || []).map(a => ({
id: a.id,
nom: a.nom,
statut: a.statut,
reel: a.reel, // Matches the updated API field name (dynamically calculated remaining budget)
nom_projet: a.nom_projet
}))
} catch (e) { console.error('Error in Active projects processing:', e) }

// STEP 7: KPI & Budget Gap
console.log('Processing KPI...')
try {
const d = kpi.data || {}
kpiData.value = {
  ecartGlobal: d.ecart_budgetaire || 0,
  tauxExecutionGlobal: d.taux_execution_global || 0,
  budgetMoyen: d.budget_moyen || 0,
  nbProjets: d.nb_projets || 0
}
} catch (e) { console.error('Error in KPI processing:', e) }

// Final update of store with enriched resources (after history is loaded)
try {
  console.log('🔄 Enrichissement des ressources pour les alertes...')
  
  // 1. On récupère les données de base
  const baseRessources = (ressourcesData.data.ressources || []);
  
  // 2. On calcule l'enrichissement localement (sans passer par le computed circular)
  const enriched = baseRessources.map(ress => {
    const prixUnitaire = Number(ress.cout_unitaire || 0);
    let totalRealFromActions = 0;
    
    // Calculer le total réel depuis l'historique chargé
    if (historique.value && Array.isArray(historique.value)) {
      historique.value.forEach(action => {
        if (action && action.nom_activite === ress.nom_activite && action.type === 'SORTIE') {
          totalRealFromActions += Number(action.montant || 0);
        }
      });
    }
    
    const computedTotalReel = totalRealFromActions;
    let computedQteReelle = prixUnitaire > 0 ? (computedTotalReel / prixUnitaire) : 0;
    computedQteReelle = Math.round(computedQteReelle);
    
    const prevTotal = Number(ress.prix_total_prev || 0);
    const isOverrun = computedTotalReel > prevTotal;
    
    return {
      id: ress.id,
      designation: ress.designation,
      type_ressource: ress.type,
      quant_prev: ress.quantite_prevue,
      prix_unitaire_prev: ress.cout_unitaire,
      prix_total_prev: ress.prix_total_prev,
      statut: ress.statut,
      nom_activite: ress.nom_activite,
      nom_projet: ress.nom_projet,
      date_creation: ress.date_creation,
      computed_qte_reelle: computedQteReelle,
      computed_total_reel: computedTotalReel,
      computed_statut: ress.statut,
      is_overrun: isOverrun
    };
  });

  // 3. On met à jour le store UNE SEULE FOIS avec les données complètes
  notificationStore.updateRessources(enriched);
  console.log(`✅ ${enriched.length} ressources synchronisées avec succès`);
  
} catch (e) { 
  console.error('❌ Erreur lors de la synchronisation des notifications:', e) 
}

console.log('✅ Dashboard chargé avec succès!')
loading.value = false

} catch (err) {
console.error('❌❌❌ ERREUR CRITIQUE:', err)
error.value = err.response?.data?.msg || 'Erreur lors du chargement des données'
loading.value = false
}
}

function handleLogout() {
authStore.logout()
router.push('/login')
}

function goToProjects() {
router.push('/projects')
}

function goToReports() {
router.push('/reports')
}

function getUserName() {
return authStore.user?.email || 'Utilisateur'
}

function getUserInitials() {
const prenom = authStore.user?.prenom || 'U'
const nom = authStore.user?.nom || ''
return (prenom.charAt(0) + nom.charAt(0)).toUpperCase()
}

function getCurrentDate() {
const options = {
weekday: 'long',
year: 'numeric',
month: 'long',
day: 'numeric'
}
return new Date().toLocaleDateString('fr-FR', options)
}

// New function to format large currency values with abbreviations (now always full number)
function formatLargeCurrency(value) {
  if (value === null || value === undefined) return '0 Ar';
  value = Number(value); // Ensure value is a number

  // Always return the full formatted number with space separators
  return new Intl.NumberFormat('fr-MG', {
    style: 'currency',
    currency: 'MGA',
    minimumFractionDigits: 0
  }).format(value).replace('MGA', 'Ar');
}

function getProgressColorClass(taux) {
  if (taux >= 100) return 'progress-danger';
  if (taux >= 80) return 'progress-warning';
  return 'progress-primary';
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

function formatDate(dateStr) {
if (!dateStr) return '-'
try {
return new Date(dateStr).toLocaleDateString('fr-FR')
} catch {
return dateStr
}
}

function formatStatutName(statut) {
const statusMap = {
'PENDING': 'En attente',
'APPROVED': 'Approuvé',
'REJECTED': 'Rejeté',
'EN_COURS': 'En cours',
'TERMINE': 'Terminé',
'EN_ATTENTE': 'En attente',
'ANNULE': 'Annulé'
}
return statusMap[statut] || statut
}

function getStatusClass(statut) {
const statusMap = {
'PENDING': 'status-pending',
'EN_ATTENTE': 'status-pending',
'APPROVED': 'status-completed',
'TERMINE': 'status-completed',
'REJECTED': 'status-cancelled',
'ANNULE': 'status-cancelled',
'EN_COURS': 'status-progress'
}
return statusMap[statut] || 'status-default'
}

function formatTypeRessource(type) {
const typeMap = {
'HUMAINE': 'Humaine',
'MATERIELLE': 'Matérielle',
'FINANCIERE': 'Financière'
}
return typeMap[type] || 'Matérielle'
}

function getTypeRessourceClass(type) {
const typeClassMap = {
'HUMAINE': 'type-humaine',
'MATERIELLE': 'type-materielle',
'FINANCIERE': 'type-financiere'
}
return typeClassMap[type] || 'type-materielle'
}
</script>

<style scoped>
* {
margin: 0;
padding: 0;
box-sizing: border-box;
}

.dashboard-wrapper {
display: flex;
min-height: 100vh;
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

/* ===== SIDEBAR ===== */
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

/* ===== MAIN WRAPPER ===== */
.main-wrapper {
margin-left: 110px;
flex: 1;
display: flex;
flex-direction: column;
min-height: 100vh;
}

/* ===== TOP HEADER ===== */
.top-header {
background: #ffffff;
display: flex;
align-items: center;
justify-content: space-between;
padding: 24px 40px;
box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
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

@media (max-width: 768px) {
  .menu-button {
    display: block;
  }
}

.page-title {
font-size: 24px;
font-weight: 700;
color: #1e293b;
margin-bottom: 4px;
}

.page-subtitle {
font-size: 14px;
color: #64748b;
font-weight: 500;
}

.header-center {
flex: 1;
display: flex;
justify-content: center;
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
gap: 20px;
}

.notification-icon-wrapper {
position: relative;
cursor: pointer;
}

.notification-icon {
width: 24px;
height: 24px;
stroke-width: 2;
color: #64748b;
}

.notification-badge {
position: absolute;
top: -5px;
right: -5px;
background-color: #ef4444;
color: white;
border-radius: 50%;
width: 20px;
height: 20px;
display: flex;
align-items: center;
justify-content: center;
font-size: 12px;
font-weight: 700;
}

.user-info {
display: flex;
flex-direction: column;
align-items: flex-end;
gap: 2px;
}

.user-name {
font-size: 14px;
font-weight: 600;
color: #1e293b;
}

.user-role {
font-size: 12px;
color: #64748b;
text-transform: uppercase;
letter-spacing: 0.5px;
}

.user-avatar {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 16px;
  cursor: pointer;
  overflow: hidden;
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* ===== CONTENT AREA ===== */
.content-area {
flex: 1;
padding: 32px 40px;
overflow-y: auto;
}

.loading-container,
.error-container {
display: flex;
flex-direction: column;
align-items: center;
justify-content: center;
min-height: 400px;
background: white;
border-radius: 16px;
padding: 40px;
box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.spinner {
width: 50px;
height: 50px;
border: 4px solid #f1f5f9;
border-top: 4px solid #667eea;
border-radius: 50%;
animation: spin 1s linear infinite;
margin-bottom: 20px;
}

@keyframes spin {
0% { transform: rotate(0deg); }
100% { transform: rotate(360deg); }
}

.error-message {
color: #dc2626;
margin-bottom: 16px;
font-weight: 500;
}

.btn-retry {
padding: 10px 24px;
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
color: white;
border: none;
border-radius: 8px;
font-weight: 600;
cursor: pointer;
transition: all 0.2s;
}

.btn-retry:hover {
transform: translateY(-2px);
box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

/* ===== DASHBOARD CONTENT ===== */
.dashboard-content {
display: flex;
flex-direction: column;
gap: 24px;
}

.section-card {
background: white;
border-radius: 16px;
padding: 28px;
box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.section-title {
font-size: 18px;
font-weight: 700;
color: #1e293b;
margin-bottom: 24px;
display: flex;
align-items: center;
gap: 12px;
}

.title-icon {
width: 24px;
height: 24px;
stroke-width: 2.5;
color: #667eea;
}

.filter-controls-reporting {
  display: flex;
  gap: 20px;
  margin-bottom: 24px;
  padding: 16px;
  background: #f8fafc;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
}

.filter-controls-reporting .filter-group {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 0;
}

.filter-controls-reporting label {
  font-size: 14px;
  font-weight: 600;
  color: #64748b;
  white-space: nowrap;
}

.filter-select {
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
  background-color: white;
  font-size: 14px;
  color: #1e293b;
  outline: none;
  transition: all 0.2s;
  min-width: 180px;
}

.filter-select:focus {
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

/* ÉTAPE 1: Budget Overview */
.budget-overview {
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
color: white;
}

.budget-overview .section-title {
color: white;
}

.budget-overview .title-icon {
color: white;
}

.budget-stats-grid {
display: grid;
grid-template-columns: repeat(3, 1fr);
gap: 20px;
}

.budget-stat-card {
background: rgba(255, 255, 255, 0.15);
backdrop-filter: blur(10px);
border-radius: 12px;
padding: 24px;
display: flex;
flex-direction: column;
gap: 12px;
border: 1px solid rgba(255, 255, 255, 0.2);
height: 100px; /* Explicit height for consistency */
}

.budget-stat-card .stat-label {
font-size: 13px;
font-weight: 600;
text-transform: uppercase;
letter-spacing: 0.5px;
opacity: 0.9;
}

.budget-stat-card .stat-value {
font-size: 32px;
font-weight: 800;
line-height: 1;
}

/* TABLE */
.table-responsive {
overflow-x: auto;
}

.data-table {
width: 100%;
border-collapse: separate;
border-spacing: 0;
}

.data-table thead {
background: #f8fafc;
}

.data-table th {
padding: 14px 16px;
text-align: left;
font-size: 12px;
font-weight: 700;
color: #64748b;
text-transform: uppercase;
letter-spacing: 0.5px;
border-bottom: 2px solid #e2e8f0;
}

.data-table tbody tr {
transition: background 0.2s;
}

.data-table tbody tr:hover {
background: #f8fafc;
}

.data-table td {
padding: 16px;
border-bottom: 1px solid #f1f5f9;
font-size: 14px;
color: #475569;
}

.project-name,
.resource-name,
.action-name {
font-weight: 600;
color: #1e293b;
}

.text-danger {
color: #ef4444;
font-weight: 600;
}

.text-success {
color: #10b981;
font-weight: 600;
}

.progress-mini {
width: 100%;
height: 8px;
background: #f1f5f9;
border-radius: 4px;
overflow: hidden;
margin-bottom: 4px;
}

.progress-mini-bar {
height: 100%;
background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
transition: width 0.5s ease;
}

.progress-mini-bar.progress-warning {
  background: linear-gradient(90deg, #f59e0b 0%, #d97706 100%);
}

.progress-mini-bar.progress-danger {
  background: linear-gradient(90deg, #ef4444 0%, #b91c1c 100%);
}

.progress-text {
font-size: 12px;
font-weight: 600;
color: #667eea;
}

.progress-text.progress-warning {
  color: #d97706;
}

.progress-text.progress-danger {
  color: #dc2626;
}

.status-badge,
.type-badge {
display: inline-block;
padding: 5px 12px;
border-radius: 12px;
font-size: 12px;
font-weight: 600;
}

.status-pending {
background: #fef3c7;
color: #92400e;
}

.status-completed {
background: #d1fae5;
color: #065f46;
}

.status-cancelled {
background: #fee2e2;
color: #991b1b;
}

.status-progress {
background: #dbeafe;
color: #1e40af;
}

.status-default {
background: #f1f5f9;
color: #475569;
}

.type-entree {
background: #d1fae5;
color: #065f46;
}

.type-sortie {
background: #fee2e2;
color: #991b1b;
}

/* TYPE RESSOURCE BADGES */
.type-ressource-badge {
display: inline-flex;
align-items: center;
gap: 6px;
padding: 6px 12px;
border-radius: 12px;
font-size: 11px;
font-weight: 700;
text-transform: uppercase;
letter-spacing: 0.5px;
}

.type-icon {
width: 14px;
height: 14px;
stroke-width: 2.5;
}

.type-humaine {
background: #dbeafe;
color: #1e40af;
}

.type-materielle {
background: #fef3c7;
color: #92400e;
}

.type-financiere {
background: #d1fae5;
color: #065f46;
}

.text-center {
text-align: center;
}

.text-muted {
color: #94a3b8;
font-style: italic;
}

.text-primary {
color: #667eea;
font-weight: 600;
}

.badge-real {
display: inline-block;
padding: 4px 10px;
background: #d1fae5;
color: #065f46;
border-radius: 8px;
font-weight: 700;
font-size: 12px;
}

/* ALERTES AMÉLIORÉES */
.alerts-grid {
display: grid;
grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
gap: 20px;
margin: 24px 0;
}

.enhanced-alert {
border-radius: 16px;
padding: 20px;
border: 2px solid;
background: white;
box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
transition: all 0.3s ease;
}

.enhanced-alert:hover {
transform: translateY(-4px);
box-shadow: 0 8px 20px rgba(0, 0, 0, 0.12);
}

.enhanced-alert.critical {
border-color: #dc2626;
background: linear-gradient(135deg, #fef2f2 0%, white 100%);
}

.enhanced-alert.danger {
border-color: #ea580c;
background: linear-gradient(135deg, #fff7ed 0%, white 100%);
}

.enhanced-alert.warning {
border-color: #f59e0b;
background: linear-gradient(135deg, #fefce8 0%, white 100%);
}

.enhanced-alert.info {
border-color: #3b82f6;
background: linear-gradient(135deg, #eff6ff 0%, white 100%);
}

.enhanced-alert-header {
display: flex;
align-items: center;
gap: 12px;
margin-bottom: 16px;
padding-bottom: 12px;
border-bottom: 1px solid rgba(0, 0, 0, 0.1);
}

.enhanced-alert-icon {
width: 32px;
height: 32px;
stroke-width: 2.5;
flex-shrink: 0;
}

.enhanced-alert.critical .enhanced-alert-icon {
color: #dc2626;
animation: pulse 2s infinite;
}

.enhanced-alert.danger .enhanced-alert-icon {
color: #ea580c;
}

.enhanced-alert.warning .enhanced-alert-icon {
color: #f59e0b;
}

.enhanced-alert.info .enhanced-alert-icon {
color: #3b82f6;
}

@keyframes pulse {
0%, 100% {
opacity: 1;
transform: scale(1);
}
50% {
opacity: 0.7;
transform: scale(1.05);
}
}

.enhanced-alert-title {
display: flex;
align-items: center;
gap: 8px;
flex: 1;
}

.alert-severity {
font-size: 13px;
font-weight: 800;
letter-spacing: 0.5px;
}

.enhanced-alert.critical .alert-severity {
color: #dc2626;
}

.enhanced-alert.danger .alert-severity {
color: #ea580c;
}

.enhanced-alert.warning .alert-severity {
color: #f59e0b;
}

.enhanced-alert.info .alert-severity {
color: #3b82f6;
}

.alert-count-badge {
display: inline-flex;
align-items: center;
justify-content: center;
min-width: 28px;
height: 28px;
padding: 0 8px;
border-radius: 14px;
font-size: 13px;
font-weight: 700;
color: white;
}

.enhanced-alert.critical .alert-count-badge {
background: #dc2626;
}

.enhanced-alert.danger .alert-count-badge {
background: #ea580c;
}

.enhanced-alert.warning .alert-count-badge {
background: #f59e0b;
}

.enhanced-alert.info .alert-count-badge {
background: #3b82f6;
}

.enhanced-alert-body {
display: flex;
flex-direction: column;
gap: 10px;
}

.enhanced-alert-item {
display: flex;
align-items: flex-start;
gap: 12px;
padding: 12px;
border-radius: 10px;
transition: all 0.2s;
}

.enhanced-alert.critical .enhanced-alert-item {
background: rgba(220, 38, 38, 0.05);
}

.enhanced-alert.critical .enhanced-alert-item:hover {
background: rgba(220, 38, 38, 0.1);
}

.enhanced-alert.danger .enhanced-alert-item {
background: rgba(234, 88, 12, 0.05);
}

.enhanced-alert.danger .enhanced-alert-item:hover {
background: rgba(234, 88, 12, 0.1);
}

.enhanced-alert.warning .enhanced-alert-item {
background: rgba(245, 158, 11, 0.05);
}

.enhanced-alert.warning .enhanced-alert-item:hover {
background: rgba(245, 158, 11, 0.1);
}

.item-icon {
width: 8px;
height: 8px;
margin-top: 6px;
flex-shrink: 0;
}

.enhanced-alert.critical .item-icon {
color: #dc2626;
}

.enhanced-alert.danger .item-icon {
color: #ea580c;
}

.enhanced-alert.warning .item-icon {
color: #f59e0b;
}

.item-content {
display: flex;
flex-direction: column;
gap: 4px;
flex: 1;
}

.item-content strong {
font-size: 14px;
font-weight: 700;
color: #1e293b;
}

.item-content span {
font-size: 13px;
color: #64748b;
line-height: 1.5;
}

.enhanced-alert-summary {
display: flex;
align-items: center;
gap: 12px;
padding: 16px;
background: rgba(59, 130, 246, 0.05);
border-radius: 10px;
}

.summary-icon {
width: 24px;
height: 24px;
color: #3b82f6;
stroke-width: 2.5;
}

.enhanced-alert-summary span {
font-size: 15px;
font-weight: 600;
color: #1e293b;
}

.empty-state {
text-align: center;
padding: 60px 20px;
color: #94a3b8;
}

.success-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    padding: 40px 20px;
}

.success-icon {
    width: 48px;
    height: 48px;
    color: #10b981;
    stroke-width: 2;
}

.success-state p {
    color: #10b981;
    font-weight: 600;
    font-size: 16px;
}

/* ÉTAPE 6: PROJETS & ACTIVITÉS */
.projects-activities-grid {
display: grid;
grid-template-columns: repeat(2, 1fr);
gap: 24px;
}

/* ÉTAPE 7: KPI SECTION */
.kpi-section {
background: #f8fafc;
border: 2px solid #e2e8f0;
}

.kpi-grid {
display: grid;
grid-template-columns: repeat(3, 1fr);
gap: 20px;
}

.kpi-card {
background: white;
border-radius: 12px;
}

.budget-stats-grid {
  perspective: 1000px;
}

.flip-card {
  background-color: transparent;
  width: 100%;
  border-radius: 12px;
  cursor: pointer;
}

.flip-card-inner {
  position: relative;
  width: 100%;
  height: 100%;
  text-align: center;
  transition: transform 0.6s;
  transform-style: preserve-3d;
  border-radius: 12px;
}

.flip-card:hover .flip-card-inner {
  transform: rotateY(180deg);
}

.flip-card-front, .flip-card-back {
  position: absolute;
  width: 100%;
  height: 100%;
  -webkit-backface-visibility: hidden;
  backface-visibility: hidden;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: rgba(255, 255, 255, 0.15);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: white;
}

.flip-card-back {
  transform: rotateY(180deg);
}

.flip-card-back .stat-value {
    font-size: 32px;
    font-weight: 800;
    line-height: 1;
}

.flip-card-front .stat-label {
    font-size: 13px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    opacity: 0.9;
}


.highlight {
  animation: highlight-animation 2s ease-out;
}

@keyframes highlight-animation {
  0% { background-color: rgba(255, 255, 0, 0.5); }
  100% { background-color: transparent; }
}

.notification-dropdown {
  position: absolute;
  top: 100%;
  right: 0;
  margin-top: 15px;
  width: 350px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
  border: 1px solid #e2e8f0;
  z-index: 1001;
  overflow: hidden;
}

.notification-header {
  padding: 16px;
  border-bottom: 1px solid #f1f5f9;
}

.notification-header h3 {
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
}

.notification-list {
  max-height: 400px;
  overflow-y: auto;
}

.notification-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-bottom: 1px solid #f8fafc;
  transition: background-color 0.2s ease;
}

.notification-item:hover {
  background-color: #f8fafc;
}

.notification-item.notification-danger {
  border-left: 4px solid #ef4444;
}

.notification-item.notification-warning {
  border-left: 4px solid #f97316;
}

.notification-content p {
  font-size: 14px;
  color: #475569;
  line-height: 1.4;
}

.notification-empty {
  padding: 40px;
  text-align: center;
  color: #94a3b8;
}

.budget-stats-grid {
  perspective: 1000px; /* Needed for 3D effect */
}

.flip-card {
  background-color: transparent;
  width: 100%;
  height: 100px; /* Adjust height as needed */
  border-radius: 12px;
  cursor: pointer;
}

.flip-card-inner {
  position: relative;
  width: 100%;
  height: 100%;
  text-align: center;
  transition: transform 0.6s;
  transform-style: preserve-3d;
  border-radius: 12px;
}

.flip-card:hover .flip-card-inner {
  transform: rotateY(180deg);
}

.flip-card-front, .flip-card-back {
  position: absolute;
  width: 100%;
  height: 100%;
  -webkit-backface-visibility: hidden; /* Safari */
  backface-visibility: hidden;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: rgba(255, 255, 255, 0.15);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: white;
}

.flip-card-back {
  transform: rotateY(180deg);
}

.history-controls {
  display: flex;
  gap: 15px;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
  background: #f8fafc;
  padding: 16px;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
}

.search-bar-wrapper {
  flex: 1;
  min-width: 250px;
}

.search-bar-refined {
  position: relative;
  display: flex;
  align-items: center;
}

.search-icon-small {
  position: absolute;
  left: 12px;
  width: 16px;
  height: 16px;
  color: #94a3b8;
  pointer-events: none;
}

.search-input-refined {
  width: 100%;
  padding: 10px 15px 10px 40px;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
  font-size: 14px;
  color: #1e293b;
  outline: none;
  transition: all 0.2s;
  background-color: white;
}

.search-input-refined:focus {
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.filter-select.mini {
  padding: 10px 15px;
  min-width: 160px;
  background-color: white;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  color: #1e293b;
  outline: none;
}

.filter-select.mini:focus {
  border-color: #667eea;
}

.history-project {
  font-weight: 700;
  color: #1e293b;
  font-size: 13px;
}

.history-activity {
  font-size: 12px;
  color: #64748b;
  font-style: italic;
}

.btn-clear-filters {
  padding: 10px 16px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  color: #64748b;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-clear-filters:hover {
  background: #f1f5f9;
  color: #1e293b;
  border-color: #cbd5e1;
}

.kpi-card-refined {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
  display: flex;
  flex-direction: column;
  gap: 16px;
  border: 1px solid #f1f5f9;
  transition: transform 0.2s;
}

.kpi-card-refined:hover {
  transform: translateY(-4px);
}

.kpi-content-top {
  display: flex;
  align-items: center;
  gap: 20px;
}

.kpi-icon-wrapper {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.kpi-icon-wrapper.blue { background: #eff6ff; color: #3b82f6; }
.kpi-icon-wrapper.orange { background: #fff7ed; color: #f97316; }
.kpi-icon-wrapper.green { background: #ecfdf5; color: #10b981; }

/* KPI Icon Scaling: Fixed size to ensure a clean, consistent design across all cards */
.kpi-icon-new {
  width: 24px;
  height: 24px;
  stroke-width: 2.5;
}

.kpi-data-main {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.kpi-label-new {
  font-size: 13px;
  font-weight: 600;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.kpi-value-new {
  font-size: 24px;
  font-weight: 800;
  color: #1e293b;
  line-height: 1.2;
}

.kpi-value-new.primary { color: #667eea; }

.kpi-footer-new {
  border-top: 1px solid #f1f5f9;
  padding-top: 12px;
}

.kpi-subtitle-new {
  font-size: 13px;
  font-weight: 500;
  color: #94a3b8;
}

.kpi-progress-compact {
  margin-top: 8px;
}

.progress-bar-thin {
  width: 100%;
  height: 6px;
  background: #f1f5f9;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill-thin {
  height: 100%;
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
  transition: width 0.5s ease;
}

/* ===== RESPONSIVE MEDIA QUERIES ===== */

/* Tablets and small laptops (under 1024px) */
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
  .budget-stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

/* Tablets (under 768px) */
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
  .top-header {
    padding: 16px 20px;
    flex-wrap: wrap;
    gap: 16px;
  }
  .header-center {
    order: 3;
    width: 100%;
    justify-content: flex-start;
  }
  .content-area {
    padding: 20px;
  }
  .budget-stats-grid,
  .projects-activities-grid,
  .kpi-grid {
    grid-template-columns: 1fr;
  }
  .filter-controls-reporting {
    flex-direction: column;
    align-items: stretch;
  }
  .filter-controls-reporting .filter-group {
    flex-direction: column;
    align-items: flex-start;
  }
  .filter-select {
    width: 100%;
  }
  .user-info {
    display: none;
  }
}

/* Phones (under 480px) */
@media (max-width: 480px) {
  .page-title {
    font-size: 20px;
  }
  .current-date {
    padding: 8px 12px;
  }
  .date-text {
    font-size: 12px;
  }
  .section-card {
    padding: 20px;
  }
}
</style>


