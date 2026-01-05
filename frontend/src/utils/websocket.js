/**
 * WebSocket连接管理器
 */

import { io } from 'socket.io-client'

class WebSocketManager {
  constructor() {
    this.socket = null
    this.connected = false
    this.reconnectAttempts = 0
    this.maxReconnectAttempts = 5
    this.reconnectInterval = 3000
    this.init()
  }

  init() {
    if (this.socket) {
      return
    }

    // 从配置文件获取后端地址
    const backendUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000'

    console.log('[WebSocket] 初始化连接:', backendUrl)

    this.socket = io(backendUrl, {
      transports: ['websocket', 'polling'],
      reconnection: true,
      reconnectionAttempts: this.maxReconnectAttempts,
      reconnectionDelay: this.reconnectInterval,
      timeout: 20000,
      autoConnect: true
    })

    this.socket.on('connect', () => {
      console.log('[WebSocket] ✅ 连接已建立, ID:', this.socket.id)
      this.connected = true
      this.reconnectAttempts = 0
    })

    this.socket.on('disconnect', (reason) => {
      console.log('[WebSocket] ❌ 连接已断开:', reason)
      this.connected = false
    })

    this.socket.on('connect_error', (error) => {
      console.error('[WebSocket] ❌ 连接错误:', error)
      this.connected = false
    })

    this.socket.on('reconnect_failed', () => {
      console.error('[WebSocket] ❌ 重连失败')
      this.connected = false
    })

    this.socket.on('reconnect', (attemptNumber) => {
      console.log('[WebSocket] ✅ 重连成功, 尝试次数:', attemptNumber)
    })
  }

  connect() {
    this.init()
    return this.socket
  }

  disconnect() {
    if (this.socket) {
      this.socket.disconnect()
      this.socket = null
      this.connected = false
    }
  }

  emit(event, data) {
    if (this.socket && this.connected) {
      console.log('[WebSocket] 📤 发送事件:', event, data)
      this.socket.emit(event, data)
    } else {
      console.warn('[WebSocket] ⚠️ 未连接，无法发送事件:', event)
    }
  }

  on(event, callback) {
    if (this.socket) {
      console.log('[WebSocket] 📥 注册监听器:', event)
      this.socket.on(event, callback)
    } else {
      console.warn('[WebSocket] ⚠️ socket 未初始化，无法注册监听器:', event)
    }
  }

  off(event, callback) {
    if (this.socket) {
      console.log('[WebSocket] 🗑️ 移除监听器:', event)
      if (callback) {
        this.socket.off(event, callback)
      } else {
        this.socket.off(event)
      }
    }
  }

  joinRoom(room) {
    if (this.socket && this.connected) {
      this.emit('join_room', { room })
    }
  }

  leaveRoom(room) {
    if (this.socket && this.connected) {
      this.emit('leave_room', { room })
    }
  }
}

export default new WebSocketManager()