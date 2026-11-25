/**
 * 数据大屏API
 */
import request from '@/utils/request'

/** 大屏1: 成绩总览 */
export function getScreenOverview() {
  return request.get('/bigscreen/overview')
}

/** 大屏2: 班级对比 */
export function getScreenClassCompare() {
  return request.get('/bigscreen/class-compare')
}

/** 大屏3: 预警分析 */
export function getScreenWarning() {
  return request.get('/bigscreen/warning-screen')
}
