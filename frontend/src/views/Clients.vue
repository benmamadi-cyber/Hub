<template>
  <AppLayout>
    <div class="page-header">
      <div>
        <h1>Clients</h1>
        <p>{{ clients.length }} client(s) enregistré(s)</p>
      </div>
      <button class="btn btn-primary" @click="openCreate">+ Nouveau client</button>
    </div>

    <div v-if="alert.msg" :class="`alert alert-${alert.type}`">{{ alert.msg }}</div>

    <div class="card">
      <div class="search-bar">
        <div class="search-input-wrapper" style="flex:1;">
          <span class="search-icon">🔍</span>
          <input v-model="search" class="form-control" placeholder="Rechercher par nom, email ou entreprise..." @input="loadClients" />
        </div>
      </div>

      <div v-if="clients.length === 0" class="empty-state">
        <div class="empty-icon">👥</div>
        <div>Aucun client trouvé</div>
      </div>
      <div v-else class="table-wrapper">
        <table>
          <thead>
            <tr><th>Nom</th><th>Entreprise</th><th>Email</th><th>Téléphone</th><th>Depuis</th><th>Actions</th></tr>
          </thead>
          <tbody>
            <tr v-for="c in clients" :key="c.id">
              <td>
                <div class="d-flex align-center gap-2">
                  <div class="avatar" style="width:32px;height:32px;font-size:0.7rem;flex-shrink:0;">
                    {{ initials(c.name) }}
                  </div>
                  <span class="fw-bold">{{ c.name }}</span>
                </div>
              </td>
              <td>{{ c.company || '—' }}</td>
              <td>{{ c.email || '—' }}</td>
              <td>{{ c.phone || '—' }}</td>
              <td class="text-muted">{{ formatDate(c.created_at) }}</td>
              <td>
                <div class="d-flex gap-2">
                  <button class="btn btn-secondary btn-sm btn-icon" @click="openEdit(c)" title="Modifier">✏️</button>
                  <button class="btn btn-secondary btn-sm btn-icon" @click="viewOrders(c)" title="Commandes">🛒</button>
                  <button v-if="auth.isAdmin" class="btn btn-danger btn-sm btn-icon" @click="deleteClient(c)" title="Supprimer">🗑️</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Client Modal -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal=false">
      <div class="modal">
        <div class="modal-header">
          <span class="modal-title">{{ editClient ? 'Modifier le client' : 'Nouveau client' }}</span>
          <button class="close-btn" @click="showModal=false">✕</button>
        </div>
        <form @submit.prevent="saveClient">
          <div class="modal-body">
            <div class="form-row">
              <div class="form-group">
                <label class="form-label">Nom complet *</label>
                <input v-model="form.name" class="form-control" required />
              </div>
              <div class="form-group">
                <label class="form-label">Entreprise</label>
                <input v-model="form.company" class="form-control" />
              </div>
            </div>
            <div class="form-row">
              <div class="form-group">
                <label class="form-label">Email</label>
                <input v-model="form.email" type="email" class="form-control" />
              </div>
              <div class="form-group">
                <label class="form-label">Téléphone</label>
                <input v-model="form.phone" class="form-control" />
              </div>
            </div>
            <div class="form-group">
              <label class="form-label">Adresse</label>
              <input v-model="form.address" class="form-control" />
            </div>
            <div class="form-group">
              <label class="form-label">Notes</label>
              <textarea v-model="form.notes" class="form-control" rows="3"></textarea>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="showModal=false">Annuler</button>
            <button type="submit" class="btn btn-primary" :disabled="saving">
              {{ saving ? 'Enregistrement...' : 'Enregistrer' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Orders Modal -->
    <div v-if="showOrdersModal" class="modal-overlay" @click.self="showOrdersModal=false">
      <div class="modal" style="max-width:680px;">
        <div class="modal-header">
          <span class="modal-title">Commandes — {{ selectedClient?.name }}</span>
          <button class="close-btn" @click="showOrdersModal=false">✕</button>
        </div>
        <div class="modal-body">
          <div v-if="clientOrders.length === 0" class="empty-state" style="padding:20px;">
            <div class="empty-icon">🛒</div>
            <div>Aucune commande</div>
          </div>
          <div v-else class="table-wrapper">
            <table>
              <thead><tr><th>#</th><th>Total</th><th>Statut</th><th>Date</th></tr></thead>
              <tbody>
                <tr v-for="o in clientOrders" :key="o.id">
                  <td>#{{ o.id }}</td>
                  <td class="fw-bold">{{ formatCurrency(o.total) }}</td>
                  <td><span :class="statusBadge(o.status)">{{ statusLabel(o.status) }}</span></td>
                  <td class="text-muted">{{ formatDate(o.created_at) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import AppLayout from '../components/AppLayout.vue'
import { useAuthStore } from '../store/auth'
import api from '../api'

const auth = useAuthStore()
const clients = ref([])
const search = ref('')
const showModal = ref(false)
const showOrdersModal = ref(false)
const editClient = ref(null)
const selectedClient = ref(null)
const clientOrders = ref([])
const saving = ref(false)
const alert = ref({ msg: '', type: 'success' })

const emptyForm = () => ({ name: '', email: '', phone: '', address: '', company: '', notes: '' })
const form = ref(emptyForm())

async function loadClients() {
  const params = {}
  if (search.value) params.search = search.value
  const { data } = await api.get('/api/clients', { params })
  clients.value = data
}

function openCreate() {
  editClient.value = null
  form.value = emptyForm()
  showModal.value = true
}

function openEdit(c) {
  editClient.value = c
  form.value = { name: c.name, email: c.email || '', phone: c.phone || '', address: c.address || '', company: c.company || '', notes: c.notes || '' }
  showModal.value = true
}

async function viewOrders(c) {
  selectedClient.value = c
  const { data } = await api.get(`/api/clients/${c.id}/orders`)
  clientOrders.value = data
  showOrdersModal.value = true
}

async function saveClient() {
  saving.value = true
  try {
    if (editClient.value) {
      await api.put(`/api/clients/${editClient.value.id}`, form.value)
      showAlert('Client mis à jour', 'success')
    } else {
      await api.post('/api/clients', form.value)
      showAlert('Client créé', 'success')
    }
    showModal.value = false
    loadClients()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Erreur', 'danger')
  } finally {
    saving.value = false
  }
}

async function deleteClient(c) {
  if (!confirm(`Supprimer "${c.name}" ?`)) return
  try {
    await api.delete(`/api/clients/${c.id}`)
    showAlert('Client supprimé', 'success')
    loadClients()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Erreur', 'danger')
  }
}

function showAlert(msg, type) {
  alert.value = { msg, type }
  setTimeout(() => { alert.value.msg = '' }, 3000)
}

function formatDate(d) {
  return new Date(d).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' })
}
function formatCurrency(v) {
  return new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR' }).format(v)
}
function initials(name) {
  return name.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase()
}
function statusLabel(s) {
  return { pending: 'En attente', confirmed: 'Confirmée', delivered: 'Livrée', cancelled: 'Annulée' }[s] || s
}
function statusBadge(s) {
  return { pending: 'badge badge-warning', confirmed: 'badge badge-primary', delivered: 'badge badge-success', cancelled: 'badge badge-danger' }[s] || 'badge badge-gray'
}

onMounted(loadClients)
</script>
