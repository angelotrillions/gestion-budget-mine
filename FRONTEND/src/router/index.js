import { createRouter, createWebHistory } from 'vue-router'
import LoginPage from '@/views/LoginPage.vue'
// import SignupPage from '@/views/SignupPage.vue' // Removed as per closed architecture
import Dashboard from '@/views/Dashboard.vue'
import ProjectsPage from '@/views/ProjectsPage.vue'
import ActivitiesPage from '@/views/ActivitiesPage.vue'
import ActionsPage from '@/views/ActionsPage.vue'
import DemandesPage from '@/views/DemandesPage.vue'
import RessourcesPage from '@/views/RessourcesPage.vue'
import ReportingV2 from '@/views/ReportingV2.vue'
import UserManagement from '@/views/UserManagement.vue' // New component import
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/login'
    },
    {
      path: '/login',
      name: 'login',
      component: LoginPage,
      meta: { requiresGuest: true }
    },
    // The /signup route is intentionally removed/not added as user registration is now Admin-controlled.
    // Any direct access to /signup would result in a 404 handled by the server, or the top level redirect.
    /*
    {
      path: '/signup',
      name: 'signup',
      component: SignupPage,
      meta: { requiresGuest: true } // This meta would need to change for closed system
    },
    */
    {
      path: '/dashboard',
      name: 'dashboard',
      component: Dashboard,
      meta: { requiresAuth: true }
    },
    {
      path: '/projects',
      name: 'projects',
      component: ProjectsPage,
      meta: { requiresAuth: true }
    },
    {
      path: '/activities/:projetId',
      name: 'activities',
      component: ActivitiesPage,
      meta: { requiresAuth: true }
    },
    {
      path: '/activities/:projetId/actions/:activiteId',
      name: 'actions',
      component: ActionsPage,
      meta: { requiresAuth: true }
    },
    {
      path: '/activities/:projetId/demandes/:activiteId',
      name: 'demandes',
      component: DemandesPage,
      meta: { requiresAuth: true }
    },
    {
      path: '/ressources',
      name: 'ressources',
      component: RessourcesPage,
      meta: { requiresAuth: true, requiresAdmin: true }
    },
    {
      path: '/reports',
      name: 'reports',
      component: ReportingV2,
      meta: { requiresAuth: true }
    },
    {
      path: '/users', // New route for user management
      name: 'users',
      component: UserManagement,
      meta: { requiresAuth: true, requiresAdmin: true } // Accessible only by authenticated Admin
    }
  ]
})

// Navigation Guard - Handles authentication and authorization
router.beforeEach(async (to, from, next) => {
  const token = localStorage.getItem('access_token')
  const isAuthenticated = !!token
  const authStore = useAuthStore()

  // If token exists but user data not loaded yet, fetch it first
  if (isAuthenticated && !authStore.user) {
    await authStore.fetchMyRole()
  }

  // Redirect /signup to /login (now that the route is removed, this handles external access if it existed)
  // Or simply prevent access to /signup if it is explicitly defined to be closed.
  // Given the route is removed, any access will lead to a 404 handled by the server, or the top level redirect.
  // The most robust way to ensure /signup cannot be accessed without an admin path would be to:
  // 1. Remove the /signup route completely from frontend routing (as done above)
  // 2. Ensure backend /signup is protected.

  // If route requires authentication and user is not authenticated
  if (to.meta.requiresAuth && !isAuthenticated) {
    next('/login')
    return
  }

  // If already logged in and trying to access login, redirect to dashboard
  // Removed redirect for signup as the route is removed.
  if (to.meta.requiresGuest && isAuthenticated && to.path === '/login') { // Only for login page now
    next('/dashboard')
    return
  }

  // RBAC: If route requires Admin role
  if (to.meta.requiresAdmin) {
    const userRole = authStore.role
    const isAdmin = userRole === 'Admin' || userRole === 'ADMIN'

    if (!isAdmin) {
      alert('⛔ Access denied: This page is reserved for Administrators')
      next('/dashboard')
      return
    }
  }

  next()
})

export default router
