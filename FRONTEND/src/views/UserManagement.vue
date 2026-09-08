<template>
  <div class="user-management-page">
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

    <main class="main-content">
      <div class="container">
        <div class="page-header">
          <div>
            <h1>Gestion des Utilisateurs</h1>
            <p class="subtitle">Créer et gérer les comptes utilisateurs</p>
          </div>
          <div class="header-buttons">
            <button @click="openModal()" class="btn btn-primary">Ajouter un Utilisateur</button>
          </div>
        </div>

        <div v-if="loading" class="loading-state">
          <div class="spinner"></div>
          <p>Chargement des utilisateurs...</p>
        </div>

        <div v-else-if="error" class="error-state">
          <p>{{ error }}</p>
          <button @click="loadUsers" class="btn btn-primary">Réessayer</button>
        </div>

        <div v-else class="table-card">
          <div v-if="users.length === 0" class="empty-state">
            <h3>Aucun utilisateur enregistré</h3>
            <p>Commencez par ajouter votre premier utilisateur</p>
            <button @click="openModal()" class="btn btn-primary">Ajouter un utilisateur</button>
          </div>

          <table v-else class="table">
            <thead>
              <tr>
                <th>Nom</th>
                <th>Prénom</th>
                <th>Email</th>
                <th>Rôle</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="user in users" :key="user.id">
                <td>{{ user.nom }}</td>
                <td>{{ user.prenom }}</td>
                <td>{{ user.email }}</td>
                <td><span class="badge" :class="getRoleClass(user.role)">{{ user.role }}</span></td>
                <td>
                  <div class="action-buttons">
                    <button @click="editUser(user)" class="btn-icon " title="Modifier">
<svg viewBox="0 0 24 24" fill="none" stroke="#0044C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z"></path></svg>
</button>
                    <button @click="confirmDelete(user)" class="btn-icon " title="Supprimer">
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

    <Modal v-if="showModal" @close="closeModal">
      <template #header>{{ editingUser ? 'Modifier l\'Utilisateur' : 'Ajouter un Utilisateur' }}</template>
      <template #body>
        <form @submit.prevent="handleSubmit">
          <div class="form-group">
            <label for="nom">Nom</label>
            <input id="nom" v-model="form.nom" type="text" required />
          </div>
          <div class="form-group">
            <label for="prenom">Prénom</label>
            <input id="prenom" v-model="form.prenom" type="text" />
          </div>
          <div class="form-group">
            <label for="email">Email</label>
            <input id="email" v-model="form.email" type="email" required />
          </div>
          <div class="form-group">
            <label for="role">Rôle</label>
            <select id="role" v-model="form.role" required>
              <option value="ADMIN">ADMIN</option>
              <option value="MANAGER">MANAGER</option>
              <option value="COMPTABLE">COMPTABLE</option>
              <option value="OPERATOR">OPERATOR</option>
            </select>
          </div>
          <div v-if="modalError" class="error-message">{{ modalError }}</div>
          <div class="modal-footer">
            <button type="button" @click="closeModal" class="btn btn-secondary">Annuler</button>
            <button type="submit" class="btn btn-primary" :disabled="submitting">
              {{ submitting ? 'Enregistrement...' : (editingUser ? 'Modifier' : 'Ajouter') }}
            </button>
          </div>
        </form>
      </template>
    </Modal>

    <ConfirmModal v-if="showDeleteModal" title="Supprimer l\'Utilisateur" :message="`Êtes-vous sûr de vouloir supprimer '${userToDelete?.email}' ?`" confirmText="Supprimer" @confirm="handleDelete" @cancel="closeDeleteModal" :loading="submitting"/>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import Breadcrumb from '@/components/Breadcrumb.vue'
import Modal from '@/components/Modal.vue'
import ConfirmModal from '@/components/ConfirmModal.vue'
import { usersAPI } from '@/api/users' // Assuming this API will be created

const authStore = useAuthStore()

const users = ref([])
const loading = ref(true)
const error = ref(null)

const showModal = ref(false)
const editingUser = ref(null)
const userToDelete = ref(null)
const showDeleteModal = ref(false)

const submitting = ref(false)
const modalError = ref(null)

const form = ref({
  nom: '',
  prenom: '',
  email: '',
  role: 'OPERATOR'
})

onMounted(() => {
  loadUsers()
})

async function loadUsers() {
  loading.value = true
  error.value = null
  try {
    const response = await usersAPI.getAllUsers()
    users.value = response.data
  } catch (err) {
    console.error('Erreur lors du chargement des utilisateurs:', err)
    error.value = err.response?.data?.msg || 'Erreur de chargement des utilisateurs.'
  } finally {
    loading.value = false
  }
}

function openModal(user = null) {
  editingUser.value = user
  if (user) {
    form.value = { ...user }
  } else {
    form.value = {
      nom: '',
      prenom: '',
      email: '',
      role: 'OPERATOR'
    }
  }
  modalError.value = null
  showModal.value = true
}

function closeModal() {
  showModal.value = false
  editingUser.value = null
}

async function handleSubmit() {
  submitting.value = true
  modalError.value = null
  try {
    if (editingUser.value) {
      await usersAPI.updateUser(editingUser.value.id, form.value)
    } else {
      await usersAPI.createUser(form.value) // Backend handles temporary password
    }
    await loadUsers()
    closeModal()
  } catch (err) {
    console.error('Erreur lors de l\'enregistrement de l\'utilisateur:', err)
    modalError.value = err.response?.data?.msg || 'Erreur lors de l\'enregistrement.'
  } finally {
    submitting.value = false
  }
}

function confirmDelete(user) {
  userToDelete.value = user
  showDeleteModal.value = true
}

function closeDeleteModal() {
  showDeleteModal.value = false
  userToDelete.value = null
}

async function handleDelete() {
  submitting.value = true
  try {
    await usersAPI.deleteUser(userToDelete.value.id)
    await loadUsers()
    closeDeleteModal()
  } catch (err) {
    console.error('Erreur lors de la suppression de l\'utilisateur:', err)
    alert(err.response?.data?.msg || 'Erreur lors de la suppression.')
  } finally {
    submitting.value = false
  }
}

function getRoleClass(role) {
  const map = {
    'ADMIN': 'admin',
    'MANAGER': 'manager',
    'COMPTABLE': 'comptable',
    'OPERATOR': 'operator'
  };
  return map[role.toUpperCase()] || 'default';
}
</script>

<style scoped>
.user-management-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.navbar {
  background: #fff;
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
  cursor: pointer;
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
  margin-bottom: 30px;
  background: white;
  padding: 30px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(30, 60, 114, 0.1);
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

.table-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(30, 60, 114, 0.1);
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

.badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
}

.badge-admin { background: #ffeb3b; color: #afb42b; } /* Yellow */
.badge-manager { background: #90caf9; color: #2196f3; } /* Light Blue */
.badge-comptable { background: #a5d6a7; color: #4caf50; } /* Light Green */
.badge-operator { background: #e0e0e0; color: #757575; } /* Grey */
.badge-default { background: #f5f5f5; color: #757575; }

.action-buttons {
  display: flex;
  gap: 8px;
  justify-content: center;
}









.btn {
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
}

.btn-primary {
  background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
  color: white;
  box-shadow: 0 4px 12px rgba(30, 60, 114, 0.3);
}

.btn-secondary {
  background: #6c757d;
  color: white;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: #666;
}

.empty-state h3 {
  color: #1e3c72;
  margin-bottom: 10px;
}

.form-group {
  margin-bottom: 16px;
}

label {
  display: block;
  margin-bottom: 6px;
  color: #444;
  font-weight: 500;
  font-size: 14px;
}

input, select {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
}

.modal-footer {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid #e9ecef;
}
.error-message {
  background: #fee;
  color: #c33;
  padding: 10px 15px;
  border-radius: 5px;
  margin-top: 10px;
  font-size: 0.9em;
}
</style>


