import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../store/auth'
import Login from '../views/Login.vue'
import Dashboard from '../views/Dashboard.vue'
import Inventory from '../views/Inventory.vue'
import Clients from '../views/Clients.vue'
import Orders from '../views/Orders.vue'
import Users from '../views/Users.vue'

const routes = [
  { path: '/login', component: Login, meta: { public: true } },
  { path: '/', redirect: '/dashboard' },
  { path: '/dashboard', component: Dashboard, meta: { title: 'Tableau de bord' } },
  { path: '/inventory', component: Inventory, meta: { title: 'Inventaire' } },
  { path: '/clients', component: Clients, meta: { title: 'Clients' } },
  { path: '/orders', component: Orders, meta: { title: 'Commandes' } },
  { path: '/users', component: Users, meta: { title: 'Utilisateurs', adminOnly: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (!to.meta.public && !auth.isAuthenticated) {
    return '/login'
  }
  if (to.meta.adminOnly && !auth.isAdmin) {
    return '/dashboard'
  }
  if (to.path === '/login' && auth.isAuthenticated) {
    return '/dashboard'
  }
})

export default router
