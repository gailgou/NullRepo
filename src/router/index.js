import { createRouter, createWebHashHistory } from 'vue-router'
import { useUserStore } from '../store/user'

let isAuthChecked = false

const routes = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue')
  },
  {
    path: '/student',
    component: () => import('../layouts/StudentLayout.vue'),
    meta: { requiresAuth: true, role: 'student' },
    children: [
      {
        path: '',
        redirect: '/student/courses'
      },
      {
        path: 'courses',
        name: 'StudentCourses',
        component: () => import('../views/student/CourseList.vue')
      },
      {
        path: 'my-courses',
        name: 'MyCourses',
        component: () => import('../views/student/MyCourses.vue')
      }
    ]
  },
  {
    path: '/teacher',
    component: () => import('../layouts/TeacherLayout.vue'),
    meta: { requiresAuth: true, role: 'teacher' },
    children: [
      {
        path: '',
        redirect: '/teacher/courses'
      },
      {
        path: 'courses',
        name: 'TeacherCourses',
        component: () => import('../views/teacher/CourseManage.vue')
      },
      {
        path: 'period',
        name: 'PeriodManage',
        component: () => import('../views/teacher/PeriodManage.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  if (!isAuthChecked) {
    userStore.checkAuth()
    isAuthChecked = true
  }
  
  if (to.meta.requiresAuth) {
    if (!userStore.isLoggedIn.value) {
      next('/login')
    } else if (to.meta.role && userStore.user.value.role !== to.meta.role) {
      next('/login')
    } else {
      next()
    }
  } else {
    if (to.path === '/login' && userStore.isLoggedIn.value) {
      if (userStore.user.value.role === 'student') {
        next('/student/courses')
      } else {
        next('/teacher/courses')
      }
    } else {
      next()
    }
  }
})

export default router
