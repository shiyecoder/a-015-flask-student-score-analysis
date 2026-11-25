/**
 * 成绩管理API
 */
import request from '@/utils/request'

/** 分页查询成绩列表 */
export function getScoreList(params) {
  return request.get('/score/list', { params })
}

/** 新增成绩 */
export function addScore(data) {
  return request.post('/score/add', data)
}

/** 修改成绩 */
export function updateScore(data) {
  return request.put('/score/update', data)
}

/** 删除成绩 */
export function deleteScore(id) {
  return request.delete(`/score/delete/${id}`)
}

/** 导入成绩 */
export function importScores(formData) {
  return request.post('/score/import', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

/** 获取所有学期列表 */
export function getSemesters() {
  return request.get('/score/semesters')
}

/** 获取所有课程列表 */
export function getCourses(params) {
  return request.get('/score/courses', { params })
}
