/**
 * Transfer API
 * 传输管理接口
 */

import request from '../utils/request'

/**
 * 获取传输状态
 * @param {string} transferId - 传输ID
 */
export function getTransferStatus(transferId) {
  return request({
    url: `/api/transfer/status/${transferId}`,
    method: 'GET'
  })
}

/**
 * 获取传输列表
 */
export function getTransferList() {
  return request({
    url: '/api/transfer/list',
    method: 'GET'
  })
}

/**
 * 取消传输任务
 * @param {string} transferId - 传输ID
 */
export function cancelTransfer(transferId) {
  return request({
    url: `/api/transfer/cancel/${transferId}`,
    method: 'POST'
  })
}