<template>
  <AppLayout>
    <div class="page-header">
      <div>
        <h1>Utilisateurs</h1>
        <p>Gestion des accès (admin uniquement)</p>
      </div>
      <button class="btn btn-primary" @click="showModal=true">+ Nouvel utilisateur</button>
    </div>

    <div v-if="alert.msg" :class="`alert alert-${alert.type}`">{{ alert.msg }}</div>

    <div class="card">
      <div class="table-wrapper">
        <table>
          <thead>
            <tr><th>Utilisateur</th><th>Email</th><th>Rôle</th><th>Statut</th><th>Créé le</th></tr>
          </thead>
          <tbody>
            <tr v-for="u in users" :key="u.id">
              <td>
                <div class="d-flex align-center gap-2">
                  <div class="avatar" style="width:32px;height:32px;font-size:0.7rem;flex-shrink:0;">
                    {{ u.username.slice(0,2).toUpperCase() }}
                  </div>
                  <span class="fw-bold">{{ u.username }}</span>
                </div>
              </td>
              <td class="text-muted">{{ u.email }}</td>
              <td>
                <span :class="u.role === 'admin' ? 'badge badge-primary' : 'badge badge-gray'">{{ u.role }}</span>
              </td>
              <td>
                <span :class="u.is_active ? 'badge badge-success' : 'badge badge-danger'">
                  {{ u.is_active ? 'Actif' : 'Inactif' }}
                </span>
              </td>
              <td class="text-muted">{{ formatDate(u.created_at) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Create User Modal -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal=false">
      <div class="modal">
        <div class="modal-header">
          <span class="modal-title">Nouvel utilisateur</span>
          <button class="close-btn" @click="showModal=false">✕</button>
        </div>
        <form @submit.prevent="createUser">
          <div class="modal-body">
            <div class="form-group">
              <label class="form-label">Nom d'utilisateur *</label>
              <input v-model="form.username" class="form-control" required />
            </div>
            <div class="form-group">
              <label class="form-label">Email *</label>
              <input v-model="form.email" type="email" class="form-control" required />
            </div>
            <div class="form-group">
              <label class="form-label">Mot de passe *</label>
              <input v-model="form.password" type="password" class="form-control" required minlength="6" />
            </div>
            <div class="form-group">
              <label class="form-label">Rôle</label>
              <select v-model="form.role" class="form-control">
                <option value="vendeur">Vendeur</option>
                <option value="admin">Administrateur</option>
              </select>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="showModal=false">Annuler</button>
            <button type="submit" class="btn btn-primary" :disabled="saving">
              {{ saving ? 'Création...' : 'Créer' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import AppLayout from '../components/AppLayout.vue'
import api from '../api'

const users = ref([])
const showModal = ref(false)
const saving = ref(false)
const alert = ref({ msg: '', type: 'success' })
const form = ref({ username: '', email: '', password: '', role: 'vendeur' })

async function loadUsers() {
  const { data } = await api.get('/api/auth/users')
  users.value = data
}

async function createUser() {
  saving.value = true
  try {
    await api.post('/api/auth/register', form.value)
    showAlert('Utilisateur créé', 'success')
    showModal.value = false
    form.value = { username: '', email: '', password: '', role: 'vendeur' }
    loadUsers()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Erreur', 'danger')
  } finally {
    saving.value = false
  }
}

function showAlert(msg, type) {
  alert.value = { msg, type }
  setTimeout(() => { alert.value.msg = '' }, 3000)
}

function formatDate(d) {
  return new Date(d).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' })
}

onMounted(loadUsers)
</script>
