/**
 * 路由配置模块
 * 定义所有页面路由，包含导航守卫实现登录拦截
 */
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录' },
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { title: '注册' },
  },
  /* 数据大屏页面在新窗口打开，不使用Layout */
  {
    path: '/screen/overview',
    name: 'ScreenOverview',
    component: () => import('@/views/bigscreen/OverviewScreen.vue'),
    meta: { title: '成绩总览大屏' },
  },
  {
    path: '/screen/class',
    name: 'ScreenClass',
    component: () => import('@/views/bigscreen/ClassScreen.vue'),
    meta: { title: '班级对比大屏' },
  },
  {
    path: '/screen/warning',
    name: 'ScreenWarning',
    component: () => import('@/views/bigscreen/WarningScreen.vue'),
    meta: { title: '预警分析大屏' },
  },
  {
    path: '/',
    component: () => import('@/layout/Layout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '首页' },
      },
      /* 学生管理 */
      {
        path: 'student/list',
        name: 'StudentList',
        component: () => import('@/views/student/StudentList.vue'),
        meta: { title: '学生列表' },
      },
      /* 成绩管理 */
      {
        path: 'score/list',
        name: 'ScoreList',
        component: () => import('@/views/score/ScoreList.vue'),
        meta: { title: '成绩列表' },
      },
      {
        path: 'score/import',
        name: 'ScoreImport',
        component: () => import('@/views/score/ScoreImport.vue'),
        meta: { title: '成绩导入' },
      },
      /* 统计分析 */
      {
        path: 'analysis/class',
        name: 'ClassAnalysis',
        component: () => import('@/views/analysis/ClassAnalysis.vue'),
        meta: { title: '班级统计' },
      },
      {
        path: 'analysis/course',
        name: 'CourseAnalysis',
        component: () => import('@/views/analysis/CourseAnalysis.vue'),
        meta: { title: '课程统计' },
      },
      {
        path: 'analysis/segment',
        name: 'SegmentAnalysis',
        component: () => import('@/views/analysis/SegmentAnalysis.vue'),
        meta: { title: '分数段统计' },
      },
      {
        path: 'analysis/ranking',
        name: 'RankingAnalysis',
        component: () => import('@/views/analysis/RankingAnalysis.vue'),
        meta: { title: '成绩排名' },
      },
      {
        path: 'analysis/personal',
        name: 'PersonalAnalysis',
        component: () => import('@/views/analysis/PersonalAnalysis.vue'),
        meta: { title: '个人分析' },
      },
      /* 预警中心 */
      {
        path: 'warning/decline',
        name: 'DeclineWarning',
        component: () => import('@/views/warning/DeclineWarning.vue'),
        meta: { title: '成绩下滑预警' },
      },
      {
        path: 'warning/low',
        name: 'LowWarning',
        component: () => import('@/views/warning/LowWarning.vue'),
        meta: { title: '持续低迷预警' },
      },
      /* 数据导出 */
      {
        path: 'export/manage',
        name: 'ExportManage',
        component: () => import('@/views/export/ExportManage.vue'),
        meta: { title: '导出管理' },
      },
      /* 系统管理 */
      {
        path: 'system/user',
        name: 'UserManage',
        component: () => import('@/views/system/UserManage.vue'),
        meta: { title: '用户管理' },
      },
      {
        path: 'system/role',
        name: 'RoleManage',
        component: () => import('@/views/system/RoleManage.vue'),
        meta: { title: '角色管理' },
      },
      {
        path: 'system/menu',
        name: 'MenuManage',
        component: () => import('@/views/system/MenuManage.vue'),
        meta: { title: '菜单管理' },
      },
      /* 个人中心 */
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/views/profile/Profile.vue'),
        meta: { title: '个人中心' },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 导航守卫：未登录时跳转到登录页
router.beforeEach((to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title ? `${to.meta.title} - 学生成绩分析系统` : '学生成绩分析系统'

  const token = localStorage.getItem('token')
  const publicPages = ['/login', '/register']

  // 大屏页面需要token但不跳转
  if (publicPages.includes(to.path)) {
    next()
  } else if (!token) {
    next('/login')
  } else {
    next()
  }
})

export default router
