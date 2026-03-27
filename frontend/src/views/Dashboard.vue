<template>
  <AppLayout>
    <div class="page-header">
      <div>
        <h1>Tableau de bord</h1>
        <p>Vue d'ensemble en temps réel</p>
      </div>
      <button class="btn btn-secondary btn-sm" @click="loadAll">🔄 Actualiser</button>
    </div>

    <!-- KPI Stats -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon" style="background:#eff6ff;">📦</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.total_products }}</div>
          <div class="stat-label">Produits</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background:#f0fdf4;">👥</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.total_clients }}</div>
          <div class="stat-label">Clients</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background:#fffbeb;">🛒</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.total_orders }}</div>
          <div class="stat-label">Commandes</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background:#fef2f2;">⚠️</div>
        <div class="stat-info">
          <div class="stat-value text-danger">{{ stats.low_stock_count }}</div>
          <div class="stat-label">Stock faible</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background:#f5f3ff;">💶</div>
        <div class="stat-info">
          <div class="stat-value">{{ formatCurrency(stats.revenue) }}</div>
          <div class="stat-label">Chiffre d'affaires</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background:#fff7ed;">⏳</div>
        <div class="stat-info">
          <div class="stat-value text-warning">{{ stats.pending_orders }}</div>
          <div class="stat-label">En attente</div>
        </div>
      </div>
    </div>

    <div class="charts-grid">
      <!-- Orders by Status chart -->
      <div class="card mb-0">
        <div class="card-header">
          <span class="card-title">Commandes par statut</span>
        </div>
        <div style="position:relative; height:220px;">
          <Doughnut v-if="chartData" :data="chartData" :options="chartOptions" />
        </div>
      </div>

      <!-- Low stock alerts -->
      <div class="card mb-0">
        <div class="card-header">
          <span class="card-title">⚠️ Alertes stock faible</span>
          <router-link to="/inventory?low_stock=1" class="btn btn-secondary btn-sm">Voir tout</router-link>
        </div>
        <div v-if="lowStock.length === 0" class="empty-state" style="padding:20px;">
          <div>✅ Tous les stocks sont suffisants</div>
        </div>
        <div v-else class="table-wrapper">
          <table>
            <thead><tr><th>Produit</th><th>Réf.</th><th>Qté</th><th>Seuil</th></tr></thead>
            <tbody>
              <tr v-for="p in lowStock" :key="p.id">
                <td class="fw-bold">{{ p.name }}</td>
                <td class="text-muted">{{ p.reference }}</td>
                <td><span class="badge badge-danger">{{ p.quantity }}</span></td>
                <td class="text-muted">{{ p.alert_threshold }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Recent orders -->
    <div class="card">
      <div class="card-header">
        <span class="card-title">Commandes récentes</span>
        <router-link to="/orders" class="btn btn-secondary btn-sm">Voir tout</router-link>
      </div>
      <div v-if="recentOrders.length === 0" class="empty-state">
        <div class="empty-icon">🛒</div>
        <div>Aucune commande pour l'instant</div>
      </div>
      <div v-else class="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>#</th><th>Client</th><th>Total</th><th>Statut</th><th>Date</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="o in recentOrders" :key="o.id">
              <td class="text-muted">#{{ o.id }}</td>
              <td class="fw-bold">{{ o.client }}</td>
              <td>{{ formatCurrency(o.total) }}</td>
              <td><span :class="statusBadge(o.status)">{{ statusLabel(o.status) }}</span></td>
              <td class="text-muted">{{ formatDate(o.created_at) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Doughnut } from 'vue-chartjs'
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from 'chart.js'
import AppLayout from '../components/AppLayout.vue'
import api from '../api'

ChartJS.register(ArcElement, Tooltip, Legend)

const stats = ref({ total_products: 0, total_clients: 0, total_orders: 0, low_stock_count: 0, revenue: 0, pending_orders: 0 })
const lowStock = ref([])
const recentOrders = ref([])
const chartData = ref(null)

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: { legend: { position: 'bottom' } }
}

const STATUS_COLORS = {
  pending: '#f59e0b',
  confirmed: '#3b82f6',
  delivered: '#16a34a',
  cancelled: '#dc2626',
}

async function loadAll() {
  const [statsRes, lowRes, recentRes, statusRes] = await Promise.all([
    api.get('/api/dashboard/stats'),
    api.get('/api/dashboard/low-stock'),
    api.get('/api/dashboard/recent-orders'),
    api.get('/api/dashboard/orders-by-status'),
  ])
  stats.value = statsRes.data
  lowStock.value = lowRes.data
  recentOrders.value = recentRes.data

  const labels = statusRes.data.map(s => statusLabel(s.status))
  const counts = statusRes.data.map(s => s.count)
  const colors = statusRes.data.map(s => STATUS_COLORS[s.status] || '#9ca3af')
  chartData.value = {
    labels,
    datasets: [{ data: counts, backgroundColor: colors, borderWidth: 2 }]
  }
}

function formatCurrency(v) {
  return new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR' }).format(v || 0)
}
function formatDate(d) {
  return new Date(d).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' })
}
function statusLabel(s) {
  return { pending: 'En attente', confirmed: 'Confirmée', delivered: 'Livrée', cancelled: 'Annulée' }[s] || s
}
function statusBadge(s) {
  return {
    pending: 'badge badge-warning',
    confirmed: 'badge badge-primary',
    delivered: 'badge badge-success',
    cancelled: 'badge badge-danger',
  }[s] || 'badge badge-gray'
}

onMounted(loadAll)
</script>
