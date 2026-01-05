/**
 * 前端配置文件
 */

export default {
  // API基础URL
  baseURL: 'http://localhost:5000',

  // WebSocket URL
  wsURL: 'ws://localhost:5000',

  // 超时时间(毫秒)
  timeout: 30000,

  // 上传文件大小限制(字节)
  maxFileSize: 1024 * 1024 * 1024, // 1GB

  // 分页大小
  pageSize: 20
}
