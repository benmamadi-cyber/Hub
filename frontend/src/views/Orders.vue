<template>
  <AppLayout>
    <div class="page-header">
      <div>
        <h1>Commandes</h1>
        <p>{{ orders.length }} commande(s)</p>
      </div>
      <button class="btn btn-primary" @click="openCreate">+ Nouvelle commande</button>
    </div>

    <div v-if="alert.msg" :class="`alert alert-${alert.type}`">{{ alert.msg }}</div>

    <div class="card">
      <div v-if="orders.length === 0" class="empty-state">
        <div class="empty-icon">🛒</div>
        <div>Aucune commande pour l'instant</div>
      </div>
      <div v-else class="table-wrapper">
        <table>
          <thead>
            <tr><th>#</th><th>Client</th><th>Produits</th><th>Total</th><th>Statut</th><th>Date</th><th>Actions</th></tr>
          </thead>
          <tbody>
            <tr v-for="o in orders" :key="o.id">
              <td class="text-muted fw-bold">#{{ o.id }}</td>
              <td>{{ o.client?.name || '—' }}</td>
              <td class="text-muted">{{ o.items.length }} article(s)</td>
              <td class="fw-bold">{{ formatCurrency(o.total) }}</td>
              <td>
                <select class="form-control" style="width:auto;padding:4px 8px;font-size:0.8rem;" :value="o.status" @change="updateStatus(o, $event.target.value)">
                  <option value="pending">En attente</option>
                  <option value="confirmed">Confirmée</option>
                  <option value="delivered">Livrée</option>
                  <option value="cancelled">Annulée</option>
                </select>
              </td>
              <td class="text-muted">{{ formatDate(o.created_at) }}</td>
              <td>
                <button class="btn btn-secondary btn-sm btn-icon" @click="viewOrder(o)" title="Détails">👁️</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Create Order Modal -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal=false">
      <div class="modal" style="max-width:680px;">
        <div class="modal-header">
          <span class="modal-title">Nouvelle commande</span>
          <button class="close-btn" @click="showModal=false">✕</button>
        </div>
        <form @submit.prevent="saveOrder">
          <div class="modal-body">
            <div class="form-group">
              <label class="form-label">Client *</label>
              <select v-model="form.client_id" class="form-control" required>
                <option :value="null" disabled>Sélectionner un client</option>
                <option v-for="c in clients" :key="c.id" :value="c.id">{{ c.name }} {{ c.company ? `(${c.company})` : '' }}</option>
              </select>
            </div>

            <div class="card-header" style="margin-bottom:8px;padding:0;">
              <span class="card-title" style="font-size:0.875rem;">Articles</span>
              <button type="button" class="btn btn-secondary btn-sm" @click="addItem">+ Ajouter</button>
            </div>

            <div v-for="(item, idx) in form.items" :key="idx" style="display:grid;grid-template-columns:2fr 1fr 1fr auto;gap:8px;align-items:end;margin-bottom:8px;">
              <div class="form-group mb-0">
                <label class="form-label" v-if="idx===0">Produit</label>
                <select v-model="item.product_id" class="form-control" required @change="fillPrice(item)">
                  <option :value="null" disabled>Produit</option>
                  <option v-for="p in availableProducts" :key="p.id" :value="p.id">{{ p.name }} ({{ p.quantity }} dispo)</option>
                </select>
              </div>
              <div class="form-group mb-0">
                <label class="form-label" v-if="idx===0">Qté</label>
                <input v-model.number="item.quantity" type="number" min="1" class="form-control" required />
              </div>
              <div class="form-group mb-0">
                <label class="form-label" v-if="idx===0">Prix unit. (€)</label>
                <input v-model.number="item.unit_price" type="number" step="0.01" min="0" class="form-control" required />
              </div>
              <button type="button" class="btn btn-danger btn-sm btn-icon" @click="removeItem(idx)" style="margin-bottom:1px;">✕</button>
            </div>

            <div v-if="form.items.length > 0" style="text-align:right;font-weight:700;margin-top:8px;">
              Total : {{ formatCurrency(orderTotal) }}
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="showModal=false">Annuler</button>
            <button type="submit" class="btn btn-primary" :disabled="saving || form.items.length === 0">
              {{ saving ? 'Création...' : 'Créer la commande' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- View Order Modal -->
    <div v-if="showViewModal" class="modal-overlay" @click.self="showViewModal=false">
      <div class="modal" style="max-width:560px;">
        <div class="modal-header">
          <span class="modal-title">Commande #{{ viewedOrder?.id }}</span>
          <button class="close-btn" @click="showViewModal=false">✕</button>
        </div>
        <div class="modal-body" v-if="viewedOrder">
          <div style="margin-bottom:12px;">
            <span class="text-muted">Client :</span> <strong>{{ viewedOrder.client?.name }}</strong>
            &nbsp;|&nbsp;
            <span :class="statusBadge(viewedOrder.status)">{{ statusLabel(viewedOrder.status) }}</span>
          </div>
          <table>
            <thead><tr><th>Produit</th><th class="text-right">Qté</th><th class="text-right">Prix unit.</th><th class="text-right">Sous-total</th></tr></thead>
            <tbody>
              <tr v-for="item in viewedOrder.items" :key="item.id">
                <td>{{ item.product?.name || `#${item.product_id}` }}</td>
                <td class="text-right">{{ item.quantity }}</td>
                <td class="text-right">{{ formatCurrency(item.unit_price) }}</td>
                <td class="text-right fw-bold">{{ formatCurrency(item.quantity * item.unit_price) }}</td>
              </tr>
            </tbody>
            <tfoot>
              <tr><td colspan="3" class="text-right fw-bold">Total</td><td class="text-right fw-bold">{{ formatCurrency(viewedOrder.total) }}</td></tr>
            </tfoot>
          </table>
        </div>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import AppLayout from '../components/AppLayout.vue'
import api from '../api'

const orders = ref([])
const clients = ref([])
const availableProducts = ref([])
const showModal = ref(false)
const showViewModal = ref(false)
const viewedOrder = ref(null)
const saving = ref(false)
const alert = ref({ msg: '', type: 'success' })

const emptyForm = () => ({ client_id: null, items: [] })
const form = ref(emptyForm())

const orderTotal = computed(() =>
  form.value.items.reduce((sum, i) => sum + (i.quantity || 0) * (i.unit_price || 0), 0)
)

async function loadOrders() {
  const { data } = await api.get('/api/orders')
  orders.value = data
}

async function openCreate() {
  form.value = emptyForm()
  const [cRes, pRes] = await Promise.all([api.get('/api/clients'), api.get('/api/products')])
  clients.value = cRes.data
  availableProducts.value = pRes.data.filter(p => p.quantity > 0)
  showModal.value = true
}

function addItem() {
  form.value.items.push({ product_id: null, quantity: 1, unit_price: 0 })
}

function removeItem(idx) {
  form.value.items.splice(idx, 1)
}

function fillPrice(item) {
  const p = availableProducts.value.find(x => x.id === item.product_id)
  if (p) item.unit_price = p.price
}

async function saveOrder() {
  saving.value = true
  try {
    await api.post('/api/orders', form.value)
    showAlert('Commande créée', 'success')
    showModal.value = false
    loadOrders()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Erreur', 'danger')
  } finally {
    saving.value = false
  }
}

async function updateStatus(order, status) {
  try {
    await api.patch(`/api/orders/${order.id}/status`, null, { params: { status } })
    order.status = status
    showAlert('Statut mis à jour', 'success')
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Erreur', 'danger')
  }
}

function viewOrder(o) {
  viewedOrder.value = o
  showViewModal.value = true
}

function showAlert(msg, type) {
  alert.value = { msg, type }
  setTimeout(() => { alert.value.msg = '' }, 3000)
}

function formatCurrency(v) {
  return new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR' }).format(v)
}
function formatDate(d) {
  return new Date(d).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' })
}
function statusLabel(s) {
  return { pending: 'En attente', confirmed: 'Confirmée', delivered: 'Livrée', cancelled: 'Annulée' }[s] || s
}
function statusBadge(s) {
  return { pending: 'badge badge-warning', confirmed: 'badge badge-primary', delivered: 'badge badge-success', cancelled: 'badge badge-danger' }[s] || 'badge badge-gray'
}

onMounted(loadOrders)
</script>
