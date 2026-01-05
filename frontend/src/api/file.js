/**
 * 文件相关API
 */

import { uploadFile as uploadFileUtil, downloadFile as downloadFileUtil } from '../utils/request'
import request from '../utils/request'

/**
 * 上传文件
 * @param {Object} options - 上传选项
 * @returns {Promise} 响应数据
 */
export function uploadFile(options) {
  const { sessionId, file, remotePath, resume = false, onProgress, signal } = options

  const formData = new FormData()
  formData.append('session_id', sessionId)
  formData.append('file', file)
  formData.append('remote_path', remotePath || '')
  formData.append('resume', resume ? 'true' : 'false')

  return request({
    url: '/api/file/upload',
    method: 'POST',
    data: formData,
    header: {
      'Content-Type': 'multipart/form-data'
    },
    isUpload: true,
    onProgress,
    signal
  })
}

/**
 * 下载文件
 * @param {Object} options - 下载选项
 * @returns {Promise} 文件路径
 */
export function downloadFile(options) {
  const { sessionId, remotePath, resume = false, onProgress, signal } = options

  return request({
    url: '/api/file/download',
    method: 'POST',
    data: {
      session_id: sessionId,
      remote_path: remotePath,
      resume
    },
    isDownload: true,
    onProgress,
    signal
  })
}

/**
 * 删除文件
 * @param {Object} data - 请求数据
 * @returns {Promise} 响应数据
 */
export function deleteFile(data) {
  return request({
    url: '/api/file/delete',
    method: 'DELETE',
    data
  })
}

/**
 * 重命名文件
 * @param {Object} data - 请求数据
 * @returns {Promise} 响应数据
 */
export function renameFile(data) {
  return request({
    url: '/api/file/rename',
    method: 'PUT',
    data
  })
}

/**
 * 获取文件信息
 * @param {Object} params - 查询参数
 * @returns {Promise} 响应数据
 */
export function getFileInfo(params) {
  return request({
    url: '/api/file/info',
    method: 'GET',
    params: params
  })
}

/**
 * 预览文件
 * @param {Object} params - 查询参数
 * @returns {Promise} 响应数据
 */
export function previewFile(params) {
  return request({
    url: '/api/file/preview',
    method: 'GET',
    params: params
  })
}

/**
 * 获取文件偏移量（用于断点续传）
 * @param {Object} params - 查询参数
 * @returns {Promise} 响应数据
 */
export function getFileOffset(params) {
  return request({
    url: '/api/file/offset',
    method: 'GET',
    params: params
  })
}
