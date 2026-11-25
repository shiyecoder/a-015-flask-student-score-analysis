/**
 * Pinia状态管理 - 用户状态
 * 管理用户登录状态、用户信息、菜单权限等全局状态
 */
import { defineStore } from 'pinia'
import { getUserInfo, getUserMenus } from '@/api/auth'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    userInfo: JSON.parse(localStorage.getItem('userInfo') || '{}'),
    menus: [],
  }),

  actions: {
    /** 设置Token并持久化 */
    setToken(token) {
      this.token = token
      localStorage.setItem('token', token)
    },

    /** 设置用户信息并持久化 */
    setUserInfo(info) {
      this.userInfo = info
      localStorage.setItem('userInfo', JSON.stringify(info))
    },

    /** 从后端获取最新用户信息 */
    async fetchUserInfo() {
      const res = await getUserInfo()
      this.setUserInfo(res.data)
      return res.data
    },

    /** 从后端获取用户菜单（根据角色权限动态获取） */
    async fetchMenus() {
      const res = await getUserMenus()
      this.menus = res.data || []
      return this.menus
    },

    /** 退出登录，清除所有状态 */
    logout() {
      this.token = ''
      this.userInfo = {}
      this.menus = []
      localStorage.removeItem('token')
      localStorage.removeItem('userInfo')
    },
  },
})
