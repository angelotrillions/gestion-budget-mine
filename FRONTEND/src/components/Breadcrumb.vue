<template>
  <nav class="breadcrumb-container">
    <div class="breadcrumb-items">
      <a
        v-for="(item, index) in breadcrumbItems"
        :key="index"
        :href="item.path"
        @click.prevent="navigateTo(item.path)"
        class="breadcrumb-item"
        :class="{ 'active': index === breadcrumbItems.length - 1 }"
      >
        <!-- Home Icon -->
        <svg v-if="item.icon === 'home'" class="breadcrumb-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <rect x="3" y="3" width="7" height="7"></rect>
          <rect x="14" y="3" width="7" height="7"></rect>
          <rect x="14" y="14" width="7" height="7"></rect>
          <rect x="3" y="14" width="7" height="7"></rect>
        </svg>

        <!-- Account Icon -->
        <svg v-else-if="item.icon === 'account'" class="breadcrumb-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
          <circle cx="12" cy="7" r="4"></circle>
        </svg>

        <!-- Project Icon -->
        <svg v-else-if="item.icon === 'project'" class="breadcrumb-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path>
        </svg>

        <!-- Activities Icon -->
        <svg v-else-if="item.icon === 'activities'" class="breadcrumb-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <line x1="8" y1="6" x2="21" y2="6"></line>
          <line x1="8" y1="12" x2="21" y2="12"></line>
          <line x1="8" y1="18" x2="21" y2="18"></line>
          <line x1="3" y1="6" x2="3.01" y2="6"></line>
          <line x1="3" y1="12" x2="3.01" y2="12"></line>
          <line x1="3" y1="18" x2="3.01" y2="18"></line>
        </svg>

        <!-- Actions Icon -->
        <svg v-else-if="item.icon === 'actions'" class="breadcrumb-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <polyline points="9 11 12 14 22 4"></polyline>
          <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"></path>
        </svg>

        <!-- Demandes Icon -->
        <svg v-else-if="item.icon === 'demandes'" class="breadcrumb-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2"></path>
          <rect x="9" y="3" width="6" height="4" rx="2"></rect>
          <path d="M9 12h6"></path>
          <path d="M9 16h6"></path>
        </svg>

        <span class="breadcrumb-text">{{ item.label }}</span>
      </a>
    </div>
  </nav>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useNavigationStore } from '@/stores/navigation'

const route = useRoute()
const router = useRouter()
const navigationStore = useNavigationStore()

// Map routes to breadcrumb items
const breadcrumbItems = computed(() => {
  const pathName = route.name
  const items = []

  // Always start with Dashboard (except when already on dashboard)
  if (pathName !== 'dashboard') {
    items.push({
      label: 'Dashboard',
      icon: 'home',
      path: '/dashboard'
    })
  }

  // Add breadcrumbs based on current route
  switch (pathName) {
    case 'dashboard':
      items.push({
        label: 'Dashboard',
        icon: 'home',
        path: '/dashboard'
      })
      break

    case 'projects':
      items.push({
        label: 'Project',
        icon: 'project',
        path: '/projects'
      })
      break

    case 'activities':
      items.push({
        label: navigationStore.projetNom || 'Projet',
        icon: 'project',
        path: '/projects'
      })
      items.push({
        label: 'Activités',
        icon: 'activities',
        path: route.path
      })
      break

    case 'actions':
      items.push({
        label: navigationStore.projetNom || 'Projet',
        icon: 'project',
        path: '/projects'
      })
      items.push({
        label: navigationStore.activiteNom || 'Activité',
        icon: 'activities',
        path: `/activities/${route.params.projetId}`
      })
      items.push({
        label: 'Dépenses',
        icon: 'actions',
        path: route.path
      })
      break

    case 'demandes':
      items.push({
        label: navigationStore.projetNom || 'Projet',
        icon: 'project',
        path: '/projects'
      })
      items.push({
        label: navigationStore.activiteNom || 'Activité',
        icon: 'activities',
        path: `/activities/${route.params.projetId}`
      })
      items.push({
        label: 'Demandes',
        icon: 'demandes',
        path: route.path
      })
      break

    case 'ressources':
      items.push({
        label: 'Catalogue Ressources',
        icon: 'demandes',
        path: '/ressources'
      })
      break

    default:
      items.push({
        label: 'Dashboard',
        icon: 'home',
        path: '/dashboard'
      })
  }

  return items
})

function navigateTo(path) {
  if (path && path !== route.path) {
    router.push(path)
  }
}
</script>

<style scoped>
.breadcrumb-container {
  display: inline-flex;
  background: linear-gradient(145deg, #ffffff 0%, #f8f9fa 100%);
  border-radius: 50px;
  padding: 8px 12px;
  box-shadow:
    0 4px 12px rgba(0, 0, 0, 0.08),
    0 2px 4px rgba(0, 0, 0, 0.04),
    inset 0 1px 2px rgba(255, 255, 255, 0.8);
  border: 1px solid rgba(0, 0, 0, 0.06);
}

.breadcrumb-items {
  display: flex;
  align-items: center;
  gap: 6px;
}

.breadcrumb-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  border-radius: 40px;
  background: transparent;
  color: #6b7280;
  text-decoration: none;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  cursor: pointer;
  position: relative;
  font-size: 14px;
  font-weight: 500;
}

.breadcrumb-icon {
  width: 18px;
  height: 18px;
  stroke-width: 2;
  transition: all 0.3s ease;
}

.breadcrumb-text {
  font-weight: 500;
  letter-spacing: 0.01em;
  transition: all 0.3s ease;
}

/* Hover state for non-active items */
.breadcrumb-item:not(.active):hover {
  background: rgba(59, 130, 246, 0.08);
  color: #3b82f6;
  transform: translateY(-1px);
}

.breadcrumb-item:not(.active):hover .breadcrumb-icon {
  transform: scale(1.1);
}

/* Active/Current item - Blue pill style from the design */
.breadcrumb-item.active {
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
  color: white;
  font-weight: 600;
  box-shadow:
    0 4px 12px rgba(59, 130, 246, 0.3),
    0 2px 6px rgba(59, 130, 246, 0.2);
  cursor: default;
  padding: 10px 24px;
}

.breadcrumb-item.active .breadcrumb-icon {
  color: white;
}

.breadcrumb-item.active .breadcrumb-text {
  font-weight: 600;
}

/* Animation for active item */
.breadcrumb-item.active {
  animation: slideIn 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateX(10px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

/* Responsive */
@media (max-width: 768px) {
  .breadcrumb-container {
    padding: 6px 10px;
  }

  .breadcrumb-item {
    padding: 8px 12px;
    font-size: 13px;
    gap: 6px;
  }

  .breadcrumb-icon {
    width: 16px;
    height: 16px;
  }

  .breadcrumb-item.active {
    padding: 8px 16px;
  }
}

@media (max-width: 480px) {
  .breadcrumb-text {
    display: none;
  }

  .breadcrumb-item.active .breadcrumb-text {
    display: inline;
  }

  .breadcrumb-item {
    padding: 8px;
  }

  .breadcrumb-item.active {
    padding: 8px 16px;
  }
}
</style>
