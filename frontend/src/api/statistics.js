/**
 * Statistics API
 * 统计信息接口
 */

import request from '../utils/request'

/**
 * 获取首页仪表盘数据
 */
export function getDashboard() {
  return request({
    url: '/api/statistics/dashboard',
    method: 'GET'
  })
}

/**
 * 获取活动日志
 * @param {number} limit - 返回数量限制
 */
export function getActivities(limit = 20) {
  return request({
    url: '/api/statistics/activities',
    method: 'GET',
    data: { limit }
  })
}

/**
 * 获取流量历史数据
 * @param {number} days - 获取最近多少天的数据
 */
export function getTraffic(days = 7) {
  return request({
    url: '/api/statistics/traffic',
    method: 'GET',
    data: { days }
  })
}

/**
 * 获取实时流量数据
 * @param {number} minutes - 获取最近多少分钟的数据
 */
export function getRealtimeTraffic(minutes = 5) {
  return request({
    url: '/api/statistics/traffic/realtime',
    method: 'GET',
    data: { minutes }
  })
}

/**
 * 获取存储空间信息
 * @param {string} sessionId - 会话ID (可选)
 */
export function getStorage(sessionId = null) {
  const data = {}
  if (sessionId) {
    data.session_id = sessionId
  }
  return request({
    url: '/api/statistics/storage',
    method: 'GET',
    data
  })
}

/**
 * 获取统计摘要
 */
export function getSummary() {
  return request({
    url: '/api/statistics/summary',
    method: 'GET'
  })
}

