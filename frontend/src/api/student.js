/**
 * 学生管理API
 */
import request from '@/utils/request'

/** 分页查询学生列表 */
export function getStudentList(params) {
  return request.get('/student/list', { params })
}

/** 新增学生 */
export function addStudent(data) {
  return request.post('/student/add', data)
}

/** 修改学生 */
export function updateStudent(data) {
  return request.put('/student/update', data)
}

/** 删除学生 */
export function deleteStudent(id) {
  return request.delete(`/student/delete/${id}`)
}

/** 获取学生详情 */
export function getStudentDetail(id) {
  return request.get(`/student/detail/${id}`)
}

/** 获取所有班级列表 */
export function getClasses() {
  return request.get('/student/classes')
}

/** 获取所有专业列表 */
export function getMajors() {
  return request.get('/student/majors')
}
