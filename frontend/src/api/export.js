/**
 * 数据导出API
 */
import request from '@/utils/request'

/** 导出成绩Excel */
export function exportExcel(params) {
  return request.get('/export/excel', {
    params,
    responseType: 'blob',
  })
}

/** 导出分析报告Excel */
export function exportAnalysisExcel(params) {
  return request.get('/export/analysis-excel', {
    params,
    responseType: 'blob',
  })
}

/** 导出分析报告PDF */
export function exportPdf(params) {
  return request.get('/export/pdf', {
    params,
    responseType: 'blob',
  })
}
