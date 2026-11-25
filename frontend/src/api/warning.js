/**
 * 预警中心API
 */
import request from '@/utils/request'

/** 成绩下滑预警 */
export function getDeclineWarning(params) {
  return request.get('/warning/decline', { params })
}

/** 持续低迷预警 */
export function getLowWarning(params) {
  return request.get('/warning/low', { params })
}

/** 预警概况 */
export function getWarningSummary() {
  return request.get('/warning/summary')
}
