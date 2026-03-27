<template>
  <div class="layout">
    <!-- Sidebar -->
    <aside class="sidebar">
      <div class="sidebar-logo">
        <span>📦</span>
        <span>StockManager</span>
      </div>
      <nav class="sidebar-nav">
        <router-link class="nav-item" to="/dashboard">
          <span class="nav-icon">📊</span> Tableau de bord
        </router-link>
        <router-link class="nav-item" to="/inventory">
          <span class="nav-icon">🗂️</span> Inventaire
        </router-link>
        <router-link class="nav-item" to="/clients">
          <span class="nav-icon">👥</span> Clients
        </router-link>
        <router-link class="nav-item" to="/orders">
          <span class="nav-icon">🛒</span> Commandes
        </router-link>
        <router-link v-if="auth.isAdmin" class="nav-item" to="/users">
          <span class="nav-icon">🔐</span> Utilisateurs
        </router-link>
      </nav>
      <div class="sidebar-footer">
        <div>{{ auth.user?.username }}</div>
        <div style="color: rgba(255,255,255,0.3); font-size:0.75rem;">{{ auth.user?.role }}</div>
      </div>
    </aside>

    <!-- Main -->
    <div class="main-content">
      <header class="topbar">
        <div class="topbar-title">{{ pageTitle }}</div>
        <div class="topbar-user">
          <div class="avatar">{{ initials }}</div>
          <span>{{ auth.user?.username }}</span>
          <button class="btn btn-secondary btn-sm" @click="handleLogout">Déconnexion</button>
        </div>
      </header>
      <main class="page">
        <slot />
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const pageTitle = computed(() => route.meta.title || 'Accueil')
const initials = computed(() => {
  const name = auth.user?.username || '?'
  return name.slice(0, 2).toUpperCase()
})

function handleLogout() {
  auth.logout()
  router.push('/login')
}
</script>
