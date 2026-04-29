import { createRouter, createWebHashHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/views/Dashboard.vue'),
    meta: { title: '仪表盘' }
  },
  {
    path: '/strategies',
    name: 'Strategies',
    component: () => import('@/views/Strategies.vue'),
    meta: { title: '策略管理' }
  },
  {
    path: '/position-calculator',
    name: 'PositionCalculator',
    component: () => import('@/views/PositionCalculator.vue'),
    meta: { title: '仓位计算' }
  },
  {
    path: '/rebalance',
    name: 'Rebalance',
    component: () => import('@/views/Rebalance.vue'),
    meta: { title: '月度调仓' }
  },
  {
    path: '/history',
    name: 'History',
    component: () => import('@/views/History.vue'),
    meta: { title: '历史记录' }
  },
  {
    path: '/charts',
    name: 'Charts',
    component: () => import('@/views/Charts.vue'),
    meta: { title: '仓位图表' }
  },
  {
    path: '/settings',
    name: 'Settings',
    component: () => import('@/views/Settings.vue'),
    meta: { title: '系统设置' }
  }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes
})

router.beforeEach((to, _from, next) => {
  document.title = `${to.meta.title} - 个人仓位量化管理系统`
  next()
})

export default router
