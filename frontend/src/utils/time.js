/**
 * 全局时间格式化工具模块
 * 统一处理系统中所有时间格式化需求
 */

/**
 * 格式化时间
 * @param {string|Date|number} time - 时间值（字符串、Date对象或时间戳）
 * @param {string} format - 格式模板，默认 'YYYY-MM-DD HH:mm:ss'
 *   支持的占位符: YYYY-年, MM-月, DD-日, HH-时, mm-分, ss-秒
 * @returns {string} 格式化后的时间字符串
 */
export function formatTime(time, format = 'YYYY-MM-DD HH:mm:ss') {
  if (!time) return ''

  let date
  if (time instanceof Date) {
    date = time
  } else if (typeof time === 'number') {
    date = new Date(time)
  } else if (typeof time === 'string') {
    // 兼容各种时间字符串格式
    date = new Date(time.replace(/-/g, '/'))
  } else {
    return ''
  }

  if (isNaN(date.getTime())) return ''

  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  const seconds = String(date.getSeconds()).padStart(2, '0')

  return format
    .replace('YYYY', year)
    .replace('MM', month)
    .replace('DD', day)
    .replace('HH', hours)
    .replace('mm', minutes)
    .replace('ss', seconds)
}

/**
 * 格式化为日期（不含时间）
 * @param {string|Date|number} time - 时间值
 * @returns {string} 格式化后的日期字符串 YYYY-MM-DD
 */
export function formatDate(time) {
  return formatTime(time, 'YYYY-MM-DD')
}

/**
 * 获取相对时间描述（如"3分钟前"）
 * @param {string|Date|number} time - 时间值
 * @returns {string} 相对时间描述
 */
export function timeAgo(time) {
  if (!time) return ''

  const date = new Date(typeof time === 'string' ? time.replace(/-/g, '/') : time)
  const now = new Date()
  const diff = Math.floor((now - date) / 1000)

  if (diff < 60) return '刚刚'
  if (diff < 3600) return `${Math.floor(diff / 60)}分钟前`
  if (diff < 86400) return `${Math.floor(diff / 3600)}小时前`
  if (diff < 2592000) return `${Math.floor(diff / 86400)}天前`
  return formatDate(time)
}
