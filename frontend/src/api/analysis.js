/**
 * 统计分析API
 */
import request from '@/utils/request'

/** 班级统计 */
export function getClassStats(params) {
  return request.get('/analysis/class-stats', { params })
}

/** 课程统计 */
export function getCourseStats(params) {
  return request.get('/analysis/course-stats', { params })
}

/** 分数段统计 */
export function getScoreSegments(params) {
  return request.get('/analysis/score-segments', { params })
}

/** 成绩排名 */
export function getScoreRanking(params) {
  return request.get('/analysis/ranking', { params })
}

/** 个人成绩趋势 */
export function getStudentTrend(studentNo) {
  return request.get(`/analysis/student-trend/${studentNo}`)
}

/** 学科优劣势雷达图数据 */
export function getStudentRadar(studentNo, params) {
  return request.get(`/analysis/student-radar/${studentNo}`, { params })
}
