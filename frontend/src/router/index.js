import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { title: '注册' }
  },
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/layouts/MainLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'DashboardHome',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '仪表板' }
      }
    ]
  },
  {
    path: '/classes',
    component: () => import('@/layouts/MainLayout.vue'),
    meta: { requiresAuth: true, roles: ['teacher'] },
    children: [
      {
        path: '',
        name: 'Classes',
        component: () => import('@/views/teacher/Classes.vue'),
        meta: { title: '班级管理' }
      },
      {
        path: ':id',
        name: 'ClassDetail',
        component: () => import('@/views/teacher/ClassDetail.vue'),
        meta: { title: '班级详情' }
      }
    ]
  },
  {
    path: '/students',
    component: () => import('@/layouts/MainLayout.vue'),
    meta: { requiresAuth: true, roles: ['teacher'] },
    children: [
      {
        path: '',
        name: 'Students',
        component: () => import('@/views/teacher/Students.vue'),
        meta: { title: '学生管理' }
      }
    ]
  },
  {
    path: '/attendance',
    component: () => import('@/layouts/MainLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Attendance',
        component: () => import('@/views/Attendance.vue'),
        meta: { title: '考勤管理' }
      }
    ]
  },
  {
    path: '/leaves',
    component: () => import('@/layouts/MainLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Leaves',
        component: () => import('@/views/Leaves.vue'),
        meta: { title: '请假管理' }
      },
      {
        path: ':id',
        name: 'LeaveDetail',
        component: () => import('@/views/LeaveDetail.vue'),
        meta: { title: '请假详情' }
      }
    ]
  },
  {
    path: '/statistics',
    component: () => import('@/layouts/MainLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Statistics',
        component: () => import('@/views/Statistics.vue'),
        meta: { title: '统计分析' }
      }
    ]
  },
  {
    path: '/logs',
    component: () => import('@/layouts/MainLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Logs',
        component: () => import('@/views/Logs.vue'),
        meta: { title: '操作日志' }
      }
    ]
  },
  {
    path: '/profile',
    component: () => import('@/layouts/MainLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Profile',
        component: () => import('@/views/Profile.vue'),
        meta: { title: '个人中心' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 考勤管理系统` : '考勤管理系统'
  
  const userStore = useUserStore()
  
  if (to.meta.requiresAuth) {
    if (!userStore.isAuthenticated) {
      next({ name: 'Login', query: { redirect: to.fullPath } })
      return
    }
    
    if (to.meta.roles && !to.meta.roles.includes(userStore.user.role)) {
      next({ name: 'Dashboard' })
      return
    }
  }
  
  if ((to.name === 'Login' || to.name === 'Register') && userStore.isAuthenticated) {
    next({ name: 'Dashboard' })
    return
  }
  
  next()
})

export default router
