/**
 * 用户管理API
 * 包含用户列表查询、增删改查、个人信息修改、密码修改、头像上传等
 */
import request from '@/utils/request'

/** 分页查询用户列表 */
export function getUserList(params) {
  return request.get('/user/list', { params })
}

/** 新增用户 */
export function addUser(data) {
  return request.post('/user/add', data)
}

/** 修改用户 */
export function updateUser(data) {
  return request.put('/user/update', data)
}

/** 删除用户 */
export function deleteUser(id) {
  return request.delete(`/user/delete/${id}`)
}

/** 修改个人信息 */
export function updateProfile(data) {
  return request.put('/user/profile', data)
}

/** 修改密码 */
export function changePassword(data) {
  return request.put('/user/password', data)
}

/** 上传头像 */
export function uploadAvatar(formData) {
  return request.post('/user/avatar', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}
