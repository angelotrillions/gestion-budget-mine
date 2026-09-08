<template>
  <div class="auth-container">
    <div class="auth-card">
      <div class="logo-section">
        <img src="/logo.png" alt="CEDII Logo" class="auth-logo" />
        <h1>Zara CEDII</h1>
      </div>
      <h2>Connexion</h2>
      <p class="subtitle">Bienvenue sur la plateforme de gestion de budget</p>

      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <input
            id="email"
            v-model="email"
            type="email"
            placeholder=" "
            required
          />
          <label for="email">Email</label>
        </div>

        <div class="form-group">
          <div class="password-input-wrapper">
            <input
              id="password"
              v-model="password"
              :type="showPassword ? 'text' : 'password'"
              placeholder=" "
              required
            />
            <label for="password">Mot de passe</label>
            <button
              type="button"
              class="toggle-password"
              @click="showPassword = !showPassword"
              :title="showPassword ? 'Cacher le mot de passe' : 'Afficher le mot de passe'"
            >
              <svg v-if="!showPassword" xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
                <circle cx="12" cy="12" r="3"></circle>
              </svg>
              <svg v-else xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path>
                <line x1="1" y1="1" x2="23" y2="23"></line>
              </svg>
            </button>
          </div>
        </div>

        <div v-if="errorMessage" class="error-message">
          <svg class="error-icon" xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="10"></circle>
            <line x1="12" y1="8" x2="12" y2="12"></line>
            <line x1="12" y1="16" x2="12.01" y2="16"></line>
          </svg>
          <span class="error-text">{{ errorMessage }}</span>
        </div>

        <button type="submit" class="btn-primary" :disabled="loading">
          {{ loading ? 'Connexion...' : 'Se connecter' }}
        </button>
      </form>


    </div>
  </div>
</template>

<script setup>
// The script setup remains exactly the same
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const email = ref('')
const password = ref('')
const errorMessage = ref('')
const loading = ref(false)
const showPassword = ref(false)

async function handleLogin() {
  loading.value = true
  errorMessage.value = ''

  const result = await authStore.login(email.value, password.value)

  loading.value = false

  if (result.success) {
    router.push('/dashboard')
  } else {
    errorMessage.value = result.error || 'Email ou mot de passe incorrect'
  }
}
</script>

<style scoped>
/* ... (Most of the style remains the same) ... */
.auth-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
  padding: 20px;
}

.auth-card {
  background: white;
  padding: 40px;
  border-radius: 16px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
  width: 100%;
  max-width: 420px;
}

.logo-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 24px;
}

.auth-logo {
  height: 80px;
  width: auto;
  object-fit: contain;
  margin-bottom: 12px;
}

h1 {
  margin: 0;
  color: #1e3c72;
  font-size: 32px;
  font-weight: 700;
  text-align: center;
}

h2 {
  margin: 0 0 8px 0;
  color: #333;
  font-size: 24px;
  text-align: center;
}

.subtitle {
  color: #666;
  text-align: center;
  margin: 0 0 30px 0;
  font-size: 14px;
}

.form-group {
  margin-bottom: 20px;
  position: relative; /* --- ADDED THIS --- */
}

/* --- NEW STYLE FOR THE LABEL --- */
label {
  position: absolute;
  top: 50%;
  left: 13px; /* 12px padding + 1px border */
  transform: translateY(-50%);
  font-size: 14px;
  color: #666;
  pointer-events: none;
  transition: all 0.2s ease-in-out;
  padding: 0;
  background: transparent;
}

input {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  transition: border-color 0.3s;
  box-sizing: border-box;
}

input:focus {
  outline: none;
  border-color: #1e3c72;
  box-shadow: 0 0 0 3px rgba(30, 60, 114, 0.1);
}

/* --- NEW STYLE FOR THE FLOATING LABEL --- */
/* These make the label rise and fall */
input:focus + label,
input:not(:placeholder-shown) + label {
  top: 0; /* Positioned at the top border */
  transform: translateY(-50%) scale(0.85); /* Move up and shrink */
  font-weight: 500;
  color: #1e3c72; /* Color when active */
  background: white; /* Add white background to cut the border */
  padding: 0 4px; /* Give a small space */
  left: 10px; /* Slightly adjust the position */
}

/* --- CHANGE HERE --- */
.password-input-wrapper {
  position: relative; /* --- ADDED THIS --- */
  display: flex;
  align-items: center;
}

.password-input-wrapper input {
  padding-right: 45px;
}

.toggle-password {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #666;
  transition: color 0.2s;
  border-radius: 4px;
  z-index: 2; /* Make sure it's on top of the label */
}

.toggle-password:hover {
  color: #1e3c72;
  background: rgba(30, 60, 114, 0.05);
}

.toggle-password:active {
  transform: translateY(-50%) scale(0.95);
}

.toggle-password svg {
  display: block;
}

.error-message {
  background: #fee;
  color: #c33;
  padding: 14px 16px;
  border-radius: 8px;
  margin-bottom: 16px;
  font-size: 15px;
  font-weight: 500;
  text-align: left;
  display: flex;
  align-items: center;
  gap: 10px;
  border: 2px solid #fcc;
  box-shadow: 0 4px 12px rgba(204, 51, 51, 0.15);
  animation: shake 0.5s ease-in-out, fadeIn 0.3s ease-in;
}

.error-icon {
  flex-shrink: 0;
  color: #c33;
}

.error-text {
  flex: 1;
}

@keyframes shake {
  0%, 100% { transform: translateX(0); }
  10%, 30%, 50%, 70%, 90% { transform: translateX(-5px); }
  20%, 40%, 60%, 80% { transform: translateX(5px); }
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.btn-primary {
  width: 100%;
  padding: 14px;
  background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 4px 12px rgba(30, 60, 114, 0.3);
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(30, 60, 114, 0.4);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.footer-text {
  text-align: center;
  margin-top: 20px;
  color: #666;
  font-size: 14px;
}

.footer-text a {
  color: #1e3c72;
  text-decoration: none;
  font-weight: 600;
}

.footer-text a:hover {
  text-decoration: underline;
  color: #2a5298;
}
</style>


