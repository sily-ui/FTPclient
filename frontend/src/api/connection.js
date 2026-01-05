/**
 * 连接相关API
 */

import request from '../utils/request'

/**
 * 连接FTP服务器
 * @param {Object} data - 连接参数
 * @returns {Promise} 响应数据
 */
export function connect(data) {
  return request({
    url: '/api/connection/connect',
    method: 'POST',
    data
  })
}

/**
 * 断开连接
 * @param {string} sessionId - 会话ID
 * @returns {Promise} 响应数据
 */
export function disconnect(sessionId) {
  return request({
    url: '/api/connection/disconnect',
    method: 'POST',
    data: { session_id: sessionId }
  })
}

/**
 * 获取连接状态
 * @param {string} sessionId - 会话ID
 * @returns {Promise} 响应数据
 */
export function getStatus(sessionId) {
  return request({
    url: '/api/connection/status',
    method: 'GET',
    data: { session_id: sessionId }
  })
}
