/**
 * HTTP请求封装
 */

import axios from 'axios'
import config from '../config'

// 创建axios实例
const instance = axios.create({
  baseURL: config.baseURL,
  timeout: config.timeout,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 响应拦截器
instance.interceptors.response.use(
  response => {
    // 处理下载响应
    if (response.config.responseType === 'blob' && response.data instanceof Blob) {
      // 从响应头获取文件名
      const disposition = response.headers['content-disposition']
      let filename = 'download'
      if (disposition && disposition.includes('filename=')) {
        const matches = disposition.match(/filename\*?=(?:UTF-8'')?([^;]+)/)
        if (matches && matches[1]) {
          filename = decodeURIComponent(matches[1])
        }
      }
      
      // 创建下载链接
      const blob = response.data
      const objectUrl = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = objectUrl
      a.download = filename
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      URL.revokeObjectURL(objectUrl)
      return { success: true, filename }
    }
    return response
  },
  error => {
    return Promise.reject(error)
  }
)

/**
 * 发送HTTP请求
 * @param {Object} options - 请求配置
 * @returns {Promise} 响应数据
 */
export function request(options) {
  const { url, method = 'GET', data, params, header = {}, isDownload = false, isUpload = false, onProgress, signal } = options

  const config = {
    url,
    method,
    data: method !== 'GET' && method !== 'HEAD' ? data : undefined,
    params: method === 'GET' || method !== 'HEAD' ? (params || data) : undefined,
    headers: header
  }

  // 如果是下载请求，设置响应类型为blob
  if (isDownload) {
    config.responseType = 'blob'
  }

  // 添加上传进度回调
  if (isUpload && onProgress) {
    config.onUploadProgress = (progressEvent) => {
      const progress = (progressEvent.loaded / progressEvent.total) * 100
      onProgress(progress)
    }
  }

  // 添加下载进度回调
  if (isDownload && onProgress) {
    config.onDownloadProgress = (progressEvent) => {
      if (progressEvent.total > 0) {
        onProgress(progressEvent)
      }
    }
  }

  // 支持AbortSignal用于取消请求
  if (signal) {
    config.signal = signal
  }

  return instance(config).then(res => {
    if (isDownload) {
      return res.data
    }
    return res.data
  }).catch(err => {
    // 处理取消请求的错误
    if (err.code === 'ERR_CANCELED' || err.name === 'CanceledError') {
      const abortError = new Error('请求被取消')
      abortError.name = 'AbortError'
      throw abortError
    }
    if (err.response) {
      throw new Error(err.response.data.message || '请求失败')
    }
    throw err
  })
}

/**
 * 上传文件
 * @param {Object} options - 上传配置
 * @returns {Promise} 响应数据
 */
export function uploadFile(options) {
  const { url, file, onProgress } = options

  const formData = new FormData()
  formData.append('file', file)

  return instance.post(url, formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    onUploadProgress: onProgress ? (progressEvent) => {
      const progress = (progressEvent.loaded / progressEvent.total) * 100
      onProgress(progress)
    } : undefined
  }).then(res => res.data)
}

/**
 * 下载文件
 * @param {Object} options - 下载配置
 * @returns {Promise} 文件地址
 */
export function downloadFile(options) {
  const { url, filename } = options

  return instance.get(url, {
    responseType: 'blob'
  }).then(res => {
    // 创建下载链接
    const blob = res.data
    const objectUrl = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = objectUrl
    a.download = filename || 'download'
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(objectUrl)
    return objectUrl
  })
}

export default request
