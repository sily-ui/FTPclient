/**
 * 目录相关API
 */

import request from '../utils/request'

/**
 * 列出目录内容
 * @param {Object} params - 查询参数
 * @returns {Promise} 响应数据
 */
export function listDirectory(params) {
  return request({
    url: '/api/directory/list',
    method: 'GET',
    params: params
  })
}

/**
 * 切换目录
 * @param {Object} data - 请求数据
 * @returns {Promise} 响应数据
 */
export function changeDirectory(data) {
  return request({
    url: '/api/directory/change',
    method: 'POST',
    data
  })
}

/**
 * 创建目录
 * @param {Object} data - 请求数据
 * @returns {Promise} 响应数据
 */
export function createDirectory(data) {
  return request({
    url: '/api/directory/create',
    method: 'POST',
    data
  })
}

/**
 * 删除目录
 * @param {Object} data - 请求数据
 * @returns {Promise} 响应数据
 */
export function removeDirectory(data) {
  return request({
    url: '/api/directory/remove',
    method: 'DELETE',
    data
  })
}
