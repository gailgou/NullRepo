import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { title: '注册', requiresAuth: false }
  },
  {
    path: '/',
    name: 'Layout',
    component: () => import('@/views/Layout.vue'),
    redirect: '/home',
    children: [
      {
        path: 'home',
        name: 'Home',
        component: () => import('@/views/Home.vue'),
        meta: { title: '首页', requiresAuth: false }
      },
      {
        path: 'activities',
        name: 'Activities',
        component: () => import('@/views/activities/ActivityList.vue'),
        meta: { title: '公益活动', requiresAuth: false }
      },
      {
        path: 'activities/:id',
        name: 'ActivityDetail',
        component: () => import('@/views/activities/ActivityDetail.vue'),
        meta: { title: '活动详情', requiresAuth: false }
      },
      {
        path: 'organizations',
        name: 'Organizations',
        component: () => import('@/views/organizations/OrganizationList.vue'),
        meta: { title: '公益组织', requiresAuth: false }
      },
      {
        path: 'organizations/:id',
        name: 'OrganizationDetail',
        component: () => import('@/views/organizations/OrganizationDetail.vue'),
        meta: { title: '组织详情', requiresAuth: false }
      },
      {
        path: 'donations',
        name: 'Donations',
        component: () => import('@/views/donations/DonationList.vue'),
        meta: { title: '公益捐赠', requiresAuth: false }
      },
      {
        path: 'needs',
        name: 'Needs',
        component: () => import('@/views/needs/NeedList.vue'),
        meta: { title: '帮扶需求', requiresAuth: false }
      },
      {
        path: 'needs/:id',
        name: 'NeedDetail',
        component: () => import('@/views/needs/NeedDetail.vue'),
        meta: { title: '需求详情', requiresAuth: false }
      },
      {
        path: 'announcements',
        name: 'Announcements',
        component: () => import('@/views/announcements/AnnouncementList.vue'),
        meta: { title: '公示公开', requiresAuth: false }
      },
      {
        path: 'announcements/:id',
        name: 'AnnouncementDetail',
        component: () => import('@/views/announcements/AnnouncementDetail.vue'),
        meta: { title: '公示详情', requiresAuth: false }
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/views/user/Profile.vue'),
        meta: { title: '个人中心', requiresAuth: true }
      },
      {
        path: 'my-activities',
        name: 'MyActivities',
        component: () => import('@/views/activities/MyActivities.vue'),
        meta: { title: '我的活动', requiresAuth: true }
      },
      {
        path: 'my-donations',
        name: 'MyDonations',
        component: () => import('@/views/donations/MyDonations.vue'),
        meta: { title: '我的捐赠', requiresAuth: true }
      },
      {
        path: 'my-needs',
        name: 'MyNeeds',
        component: () => import('@/views/needs/MyNeeds.vue'),
        meta: { title: '我的需求', requiresAuth: true }
      },
      {
        path: 'admin/dashboard',
        name: 'AdminDashboard',
        component: () => import('@/views/admin/Dashboard.vue'),
        meta: { title: '管理员控制台', requiresAuth: true, roles: ['admin'] }
      },
      {
        path: 'admin/organizations',
        name: 'AdminOrganizations',
        component: () => import('@/views/admin/Organizations.vue'),
        meta: { title: '组织审核', requiresAuth: true, roles: ['admin'] }
      },
      {
        path: 'admin/users',
        name: 'AdminUsers',
        component: () => import('@/views/admin/Users.vue'),
        meta: { title: '用户管理', requiresAuth: true, roles: ['admin'] }
      },
      {
        path: 'org/dashboard',
        name: 'OrgDashboard',
        component: () => import('@/views/organization/Dashboard.vue'),
        meta: { title: '组织控制台', requiresAuth: true, roles: ['organization'] }
      },
      {
        path: 'org/activities',
        name: 'OrgActivities',
        component: () => import('@/views/organization/Activities.vue'),
        meta: { title: '活动管理', requiresAuth: true, roles: ['organization'] }
      },
      {
        path: 'org/activity/create',
        name: 'OrgActivityCreate',
        component: () => import('@/views/organization/ActivityForm.vue'),
        meta: { title: '发布活动', requiresAuth: true, roles: ['organization'] }
      },
      {
        path: 'org/activity/edit/:id',
        name: 'OrgActivityEdit',
        component: () => import('@/views/organization/ActivityForm.vue'),
        meta: { title: '编辑活动', requiresAuth: true, roles: ['organization'] }
      },
      {
        path: 'org/donations',
        name: 'OrgDonations',
        component: () => import('@/views/organization/Donations.vue'),
        meta: { title: '捐赠管理', requiresAuth: true, roles: ['organization'] }
      },
      {
        path: 'org/needs',
        name: 'OrgNeeds',
        component: () => import('@/views/organization/Needs.vue'),
        meta: { title: '需求对接', requiresAuth: true, roles: ['organization'] }
      },
      {
        path: 'org/announcements',
        name: 'OrgAnnouncements',
        component: () => import('@/views/organization/Announcements.vue'),
        meta: { title: '公示管理', requiresAuth: true, roles: ['organization'] }
      },
      {
        path: 'org/announcement/create',
        name: 'OrgAnnouncementCreate',
        component: () => import('@/views/organization/AnnouncementForm.vue'),
        meta: { title: '发布公示', requiresAuth: true, roles: ['organization'] }
      },
      {
        path: 'org/register',
        name: 'OrgRegister',
        component: () => import('@/views/organization/OrganizationRegister.vue'),
        meta: { title: '组织入驻', requiresAuth: true, roles: ['organization'] }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
    meta: { title: '页面不存在' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 公益志愿平台` : '公益志愿平台'
  
  const userStore = useUserStore()
  const requiresAuth = to.meta.requiresAuth
  const allowedRoles = to.meta.roles

  console.log('[Router] Navigating from:', from.path, 'to:', to.path)
  console.log('[Router] requiresAuth:', requiresAuth, 'isLoggedIn:', userStore.isLoggedIn)
  console.log('[Router] allowedRoles:', allowedRoles, 'userRole:', userStore.role)
  console.log('[Router] user data:', userStore.user)

  if (requiresAuth && !userStore.isLoggedIn) {
    console.log('[Router] Not logged in, redirecting to login')
    next({ name: 'Login', query: { redirect: to.fullPath } })
    return
  }

  if (allowedRoles && allowedRoles.length > 0) {
    if (!allowedRoles.includes(userStore.role)) {
      console.log('[Router] Role not allowed, redirecting to home')
      ElMessage.warning('您没有权限访问该页面')
      next({ name: 'Home' })
      return
    }
  }

  console.log('[Router] All checks passed, proceeding to:', to.path)
  next()
})

export default router
