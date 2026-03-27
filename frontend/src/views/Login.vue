<template>
  <div class="login-wrapper">
    <div class="login-card">
      <div class="login-logo">
        <h1>📦 StockManager</h1>
        <p>Gestion des stocks et clients à distance</p>
      </div>

      <div v-if="error" class="alert alert-danger">{{ error }}</div>

      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label class="form-label">Nom d'utilisateur</label>
          <input v-model="form.username" class="form-control" placeholder="admin" required autocomplete="username" />
        </div>
        <div class="form-group">
          <label class="form-label">Mot de passe</label>
          <input v-model="form.password" type="password" class="form-control" placeholder="••••••••" required autocomplete="current-password" />
        </div>
        <button class="btn btn-primary" style="width:100%; justify-content:center;" :disabled="loading">
          {{ loading ? 'Connexion...' : 'Se connecter' }}
        </button>
      </form>

      <p style="text-align:center; margin-top:16px; font-size:0.8rem; color:#9ca3af;">
        Compte démo : <strong>admin</strong> / <strong>admin123</strong>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'

const auth = useAuthStore()
const router = useRouter()
const form = ref({ username: '', password: '' })
const error = ref('')
const loading = ref(false)

async function handleLogin() {
  error.value = ''
  loading.value = true
  try {
    await auth.login(form.value.username, form.value.password)
    router.push('/dashboard')
  } catch (e) {
    error.value = e.response?.data?.detail || 'Erreur de connexion'
  } finally {
    loading.value = false
  }
}
</script>
