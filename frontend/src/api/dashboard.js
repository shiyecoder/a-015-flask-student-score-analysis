/**
 * 仪表盘API
 */
import request from '@/utils/request'

/** 获取首页概览数据 */
export function getDashboardOverview() {
  return request.get('/dashboard/overview')
}
