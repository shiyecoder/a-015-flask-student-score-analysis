/**
 * 角色管理API
 */
import request from '@/utils/request'

/** 分页查询角色列表 */
export function getRoleList(params) {
  return request.get('/role/list', { params })
}

/** 获取全部角色（下拉选择） */
export function getAllRoles() {
  return request.get('/role/all')
}

/** 新增角色 */
export function addRole(data) {
  return request.post('/role/add', data)
}

/** 修改角色 */
export function updateRole(data) {
  return request.put('/role/update', data)
}

/** 删除角色 */
export function deleteRole(id) {
  return request.delete(`/role/delete/${id}`)
}

/** 获取角色已分配的菜单ID */
export function getRoleMenus(roleId) {
  return request.get(`/role/menus/${roleId}`)
}

/** 为角色分配菜单 */
export function assignMenus(data) {
  return request.post('/role/menus/assign', data)
}
