<template>
  <AppLayout>
    <div class="page-header">
      <div>
        <h1>Inventaire</h1>
        <p>{{ products.length }} produit(s)</p>
      </div>
      <button class="btn btn-primary" @click="openCreate">+ Nouveau produit</button>
    </div>

    <div v-if="alert.msg" :class="`alert alert-${alert.type}`">{{ alert.msg }}</div>

    <div class="card">
      <div class="search-bar">
        <div class="search-input-wrapper" style="flex:1;">
          <span class="search-icon">🔍</span>
          <input v-model="search" class="form-control" placeholder="Rechercher par nom ou référence..." @input="loadProducts" />
        </div>
        <select v-model="filterCategory" class="form-control" style="width:180px;" @change="loadProducts">
          <option value="">Toutes catégories</option>
          <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
        </select>
        <label style="display:flex;align-items:center;gap:6px;font-size:0.875rem;white-space:nowrap;cursor:pointer;">
          <input type="checkbox" v-model="filterLowStock" @change="loadProducts" /> Stock faible
        </label>
      </div>

      <div v-if="products.length === 0" class="empty-state">
        <div class="empty-icon">📦</div>
        <div>Aucun produit trouvé</div>
      </div>
      <div v-else class="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>Produit</th><th>Réf.</th><th>Catégorie</th><th>Prix</th><th>Stock</th><th>Statut</th><th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in products" :key="p.id">
              <td>
                <div class="fw-bold">{{ p.name }}</div>
                <div class="text-muted" style="font-size:0.75rem;">{{ p.description }}</div>
              </td>
              <td class="text-muted">{{ p.reference }}</td>
              <td>{{ p.category?.name || '—' }}</td>
              <td class="fw-bold">{{ formatCurrency(p.price) }}</td>
              <td>
                <div class="stock-bar">
                  <span :class="stockClass(p)">{{ p.quantity }}</span>
                  <div class="stock-bar-bg">
                    <div class="stock-bar-fill" :style="stockBarStyle(p)"></div>
                  </div>
                </div>
              </td>
              <td>
                <span v-if="p.quantity === 0" class="badge badge-danger">Rupture</span>
                <span v-else-if="p.quantity <= p.alert_threshold" class="badge badge-warning">Faible</span>
                <span v-else class="badge badge-success">OK</span>
              </td>
              <td>
                <div class="d-flex gap-2">
                  <button class="btn btn-secondary btn-sm btn-icon" @click="openEdit(p)" title="Modifier">✏️</button>
                  <button class="btn btn-secondary btn-sm btn-icon" @click="openStock(p)" title="Ajuster stock">📊</button>
                  <button v-if="auth.isAdmin" class="btn btn-danger btn-sm btn-icon" @click="deleteProduct(p)" title="Supprimer">🗑️</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Product Modal -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal=false">
      <div class="modal">
        <div class="modal-header">
          <span class="modal-title">{{ editProduct ? 'Modifier le produit' : 'Nouveau produit' }}</span>
          <button class="close-btn" @click="showModal=false">✕</button>
        </div>
        <form @submit.prevent="saveProduct">
          <div class="modal-body">
            <div class="form-row">
              <div class="form-group">
                <label class="form-label">Nom *</label>
                <input v-model="form.name" class="form-control" required />
              </div>
              <div class="form-group">
                <label class="form-label">Référence *</label>
                <input v-model="form.reference" class="form-control" required :disabled="!!editProduct" />
              </div>
            </div>
            <div class="form-group">
              <label class="form-label">Description</label>
              <input v-model="form.description" class="form-control" />
            </div>
            <div class="form-row">
              <div class="form-group">
                <label class="form-label">Prix (€) *</label>
                <input v-model.number="form.price" type="number" step="0.01" min="0" class="form-control" required />
              </div>
              <div class="form-group">
                <label class="form-label">Catégorie</label>
                <select v-model="form.category_id" class="form-control">
                  <option :value="null">Sans catégorie</option>
                  <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
                </select>
              </div>
            </div>
            <div class="form-row">
              <div class="form-group">
                <label class="form-label">Quantité</label>
                <input v-model.number="form.quantity" type="number" min="0" class="form-control" />
              </div>
              <div class="form-group">
                <label class="form-label">Seuil d'alerte</label>
                <input v-model.number="form.alert_threshold" type="number" min="0" class="form-control" />
              </div>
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

    <!-- Stock Modal -->
    <div v-if="showStockModal" class="modal-overlay" @click.self="showStockModal=false">
      <div class="modal">
        <div class="modal-header">
          <span class="modal-title">Ajuster le stock — {{ stockProduct?.name }}</span>
          <button class="close-btn" @click="showStockModal=false">✕</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label class="form-label">Nouvelle quantité</label>
            <input v-model.number="newQty" type="number" min="0" class="form-control" />
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-secondary" @click="showStockModal=false">Annuler</button>
          <button class="btn btn-primary" @click="updateStock" :disabled="saving">Mettre à jour</button>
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
const products = ref([])
const categories = ref([])
const search = ref('')
const filterCategory = ref('')
const filterLowStock = ref(false)
const showModal = ref(false)
const showStockModal = ref(false)
const editProduct = ref(null)
const stockProduct = ref(null)
const newQty = ref(0)
const saving = ref(false)
const alert = ref({ msg: '', type: 'success' })

const emptyForm = () => ({ name: '', reference: '', description: '', price: 0, quantity: 0, alert_threshold: 5, category_id: null })
const form = ref(emptyForm())

async function loadProducts() {
  const params = {}
  if (search.value) params.search = search.value
  if (filterCategory.value) params.category_id = filterCategory.value
  if (filterLowStock.value) params.low_stock = true
  const { data } = await api.get('/api/products', { params })
  products.value = data
}

async function loadCategories() {
  const { data } = await api.get('/api/products/categories')
  categories.value = data
}

function openCreate() {
  editProduct.value = null
  form.value = emptyForm()
  showModal.value = true
}

function openEdit(p) {
  editProduct.value = p
  form.value = { name: p.name, reference: p.reference, description: p.description || '', price: p.price, quantity: p.quantity, alert_threshold: p.alert_threshold, category_id: p.category_id }
  showModal.value = true
}

function openStock(p) {
  stockProduct.value = p
  newQty.value = p.quantity
  showStockModal.value = true
}

async function saveProduct() {
  saving.value = true
  try {
    if (editProduct.value) {
      await api.put(`/api/products/${editProduct.value.id}`, form.value)
      showAlert('Produit mis à jour', 'success')
    } else {
      await api.post('/api/products', form.value)
      showAlert('Produit créé', 'success')
    }
    showModal.value = false
    loadProducts()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Erreur', 'danger')
  } finally {
    saving.value = false
  }
}

async function updateStock() {
  saving.value = true
  try {
    await api.patch(`/api/products/${stockProduct.value.id}/stock`, null, { params: { quantity: newQty.value } })
    showAlert('Stock mis à jour', 'success')
    showStockModal.value = false
    loadProducts()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Erreur', 'danger')
  } finally {
    saving.value = false
  }
}

async function deleteProduct(p) {
  if (!confirm(`Supprimer "${p.name}" ?`)) return
  try {
    await api.delete(`/api/products/${p.id}`)
    showAlert('Produit supprimé', 'success')
    loadProducts()
  } catch (e) {
    showAlert(e.response?.data?.detail || 'Erreur', 'danger')
  }
}

function showAlert(msg, type) {
  alert.value = { msg, type }
  setTimeout(() => { alert.value.msg = '' }, 3000)
}

function formatCurrency(v) {
  return new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR' }).format(v)
}

function stockClass(p) {
  if (p.quantity === 0) return 'badge badge-danger'
  if (p.quantity <= p.alert_threshold) return 'badge badge-warning'
  return 'text-success fw-bold'
}

function stockBarStyle(p) {
  const pct = Math.min(100, (p.quantity / Math.max(p.alert_threshold * 3, 1)) * 100)
  const color = p.quantity === 0 ? '#dc2626' : p.quantity <= p.alert_threshold ? '#d97706' : '#16a34a'
  return { width: pct + '%', background: color }
}

onMounted(() => { loadProducts(); loadCategories() })
</script>
