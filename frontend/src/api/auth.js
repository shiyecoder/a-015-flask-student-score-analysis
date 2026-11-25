/**
 * 认证相关API
 * 包含登录、注册、获取用户信息、获取用户菜单等接口
 */
import request from '@/utils/request'

/** 用户登录 */
export function login(data) {
  return request.post('/auth/login', data)
}

/** 用户注册 */
export function register(data) {
  return request.post('/auth/register', data)
}

/** 获取当前用户信息 */
export function getUserInfo() {
  return request.get('/auth/info')
}

/** 获取当前用户菜单（根据角色权限动态返回） */
export function getUserMenus() {
  return request.get('/auth/menus')
}
