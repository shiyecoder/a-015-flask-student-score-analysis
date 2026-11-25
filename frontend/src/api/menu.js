/**
 * 菜单管理API
 */
import request from '@/utils/request'

/** 获取菜单树 */
export function getMenuList() {
  return request.get('/menu/list')
}

/** 获取全部菜单（用于角色分配） */
export function getAllMenus() {
  return request.get('/menu/all')
}

/** 新增菜单 */
export function addMenu(data) {
  return request.post('/menu/add', data)
}

/** 修改菜单 */
export function updateMenu(data) {
  return request.put('/menu/update', data)
}

/** 删除菜单 */
export function deleteMenu(id) {
  return request.delete(`/menu/delete/${id}`)
}
