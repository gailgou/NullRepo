import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/views/Layout.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '首页', icon: 'HomeFilled' }
      },
      {
        path: 'attendance',
        name: 'Attendance',
        component: () => import('@/views/attendance/Attendance.vue'),
        meta: { title: '打卡', icon: 'Clock' }
      },
      {
        path: 'attendance-history',
        name: 'AttendanceHistory',
        component: () => import('@/views/attendance/History.vue'),
        meta: { title: '考勤历史', icon: 'Document' }
      },
      {
        path: 'makeup-card',
        name: 'MakeUpCard',
        component: () => import('@/views/makeup/MakeUpCard.vue'),
        meta: { title: '补卡申请', icon: 'EditPen' }
      },
      {
        path: 'my-makeup-cards',
        name: 'MyMakeUpCards',
        component: () => import('@/views/makeup/MyCards.vue'),
        meta: { title: '我的补卡', icon: 'List' }
      },
      {
        path: 'pending-approvals',
        name: 'PendingApprovals',
        component: () => import('@/views/approval/Pending.vue'),
        meta: { 
          title: '待审批', 
          icon: 'DocumentChecked',
          roles: ['approver', 'admin']
        }
      },
      {
        path: 'statistics-daily',
        name: 'StatisticsDaily',
        component: () => import('@/views/statistics/Daily.vue'),
        meta: { 
          title: '每日统计', 
          icon: 'DataLine',
          roles: ['admin', 'approver']
        }
      },
      {
        path: 'statistics-monthly',
        name: 'StatisticsMonthly',
        component: () => import('@/views/statistics/Monthly.vue'),
        meta: { 
          title: '月度统计', 
          icon: 'DataBoard',
          roles: ['admin', 'approver']
        }
      },
      {
        path: 'locations',
        name: 'Locations',
        component: () => import('@/views/admin/Locations.vue'),
        meta: { 
          title: '打卡地点', 
          icon: 'Location',
          roles: ['admin']
        }
      },
      {
        path: 'rules',
        name: 'Rules',
        component: () => import('@/views/admin/Rules.vue'),
        meta: { 
          title: '考勤规则', 
          icon: 'Setting',
          roles: ['admin']
        }
      },
      {
        path: 'users',
        name: 'Users',
        component: () => import('@/views/admin/Users.vue'),
        meta: { 
          title: '用户管理', 
          icon: 'User',
          roles: ['admin']
        }
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/views/Profile.vue'),
        meta: { title: '个人中心', icon: 'UserFilled' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to, from, next) => {
  const userStore = useUserStore()
  const token = localStorage.getItem('token')

  if (to.meta.requiresAuth !== false && !token) {
    next('/login')
    return
  }

  if (to.path === '/login' && token) {
    try {
      if (!userStore.user) {
        await userStore.getProfile(true)
      }
      next('/dashboard')
      return
    } catch (error) {
      localStorage.removeItem('token')
      next('/login')
      return
    }
  }

  if (token && !userStore.user) {
    try {
      await userStore.getProfile()
    } catch (error) {
      localStorage.removeItem('token')
      next('/login')
      return
    }
  }

  if (to.meta.roles && userStore.user) {
    if (!to.meta.roles.includes(userStore.user.role)) {
      next('/dashboard')
      return
    }
  }

  next()
})

export default router
