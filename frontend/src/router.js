import { createRouter, createWebHistory } from 'vue-router'
import { useConnectionStore } from './store/connection'

const routes = [
  {
    path: '/home',
    name: 'Index',
    component: () => import('./pages/index/index.vue')
  },
  {
    path: '/connect',
    name: 'Connect',
    component: () => import('./pages/connect/connect.vue')
  },
  {
    path: '/files',
    name: 'Files',
    component: () => import('./pages/files/files.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/',
    redirect: '/home' // 重定向首页
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 全局路由守卫（移除文件管理页面的访问限制）
router.beforeEach((to, from, next) => {
  // 允许所有页面访问，不再检查连接状态
  next()
})

export default router
