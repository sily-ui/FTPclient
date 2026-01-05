/**
 * 连接状态管理
 */

import { defineStore } from 'pinia'
import api from '../api'

export const useConnectionStore = defineStore('connection', {
  state: () => ({
    sessionId: '',
    connected: false,
    serverInfo: {
      host: '',
      port: 21,
      welcomeMessage: ''
    },
    currentDirectory: '/',
    clientIp: '',
    protocolEvents: []  // 协议事件列表
  }),

  getters: {
    isConnected: (state) => state.connected
  },

  actions: {
    async connect(connectionInfo) {
      try {
        const res = await api.connection.connect(connectionInfo)

        if (res.code === 200) {
          this.sessionId = res.data.session_id
          this.serverInfo = {
            ...res.data.server_info,
            username: connectionInfo.username,  // 保存用户名
            passive: connectionInfo.passive     // 保存传输模式
          }
          this.clientIp = res.data.client_ip || ''
          this.connected = true
          this.protocolEvents = []  // 清空旧事件

          // 保存连接信息到本地存储
          localStorage.setItem('sessionId', this.sessionId)
          localStorage.setItem('serverInfo', JSON.stringify(this.serverInfo))
          localStorage.setItem('clientIp', this.clientIp)

          // 立即加入 WebSocket 房间并注册协议事件监听器
          try {
            const ws = await import('../utils/websocket')

            console.log('[连接] WebSocket 实例:', ws.default)
            console.log('[连接] WebSocket 连接状态:', ws.default.connected)

            // 注册协议事件监听器
            const eventHandler = (data) => {
              console.log('[Store] ✅ 收到 protocol_event:', data)
              this.protocolEvents.push(data)
              // 限制数组长度为 200
              if (this.protocolEvents.length > 200) {
                this.protocolEvents.shift()
              }
              console.log('[Store] protocolEvents 长度:', this.protocolEvents.length)
            }

            // 先测试：监听所有事件
            ws.default.socket.onAny((eventName, ...args) => {
              console.log('[Store] 收到 WebSocket 事件:', eventName, args)
            })

            // 移除旧的监听器（如果有）
            ws.default.off('protocol_event')
            // 添加新的监听器
            ws.default.on('protocol_event', eventHandler)
            console.log('[连接] ✅ 已注册 protocol_event 监听器')

            // 监听房间加入确认
            ws.default.on('room_joined', (data) => {
              console.log('[连接] ✅ 已加入房间:', data)
            })

            // 等待 WebSocket 连接后再加入房间
            const joinRoom = () => {
              if (ws.default.connected) {
                ws.default.emit('join_room', { room: `session_${this.sessionId}` })
                console.log('[连接] 📨 发送 join_room 请求:', `session_${this.sessionId}`)
              } else {
                console.log('[连接] ⏳ WebSocket 未连接，等待连接...')
                // 等待连接建立
                ws.default.socket.once('connect', () => {
                  console.log('[连接] ✅ WebSocket 已连接，现在加入房间')
                  ws.default.emit('join_room', { room: `session_${this.sessionId}` })
                  console.log('[连接] 📨 发送 join_room 请求:', `session_${this.sessionId}`)
                })
              }
            }

            joinRoom()
          } catch (error) {
            console.error('[连接] ❌ WebSocket 设置失败:', error)
          }

          // 添加连接成功的活动日志
          const { useTransferStore } = await import('./transfer')
          const transferStore = useTransferStore()
          transferStore.addActivityLog(`连接到服务器: ${this.serverInfo.host}:${this.serverInfo.port} (成功)`)

          return res
        } else {
          throw new Error(res.message)
        }
      } catch (error) {
        console.error('连接失败:', error)
        throw error
      }
    },

    async disconnect() {
      try {
        // 保存服务器信息用于日志
        const serverHost = this.serverInfo.host
        const serverPort = this.serverInfo.port

        if (this.sessionId) {
          await api.connection.disconnect(this.sessionId)
        }

        // 添加断开连接的活动日志
        if (serverHost) {
          const { useTransferStore } = await import('./transfer')
          const transferStore = useTransferStore()
          transferStore.addActivityLog(`断开连接: ${serverHost}:${serverPort}`)
        }

        this.sessionId = ''
        this.connected = false
        this.serverInfo = {
          host: '',
          port: 21,
          welcomeMessage: ''
        }
        this.clientIp = ''
        this.protocolEvents = []  // 清空协议事件

        // 清除本地存储
        localStorage.removeItem('sessionId')
        localStorage.removeItem('serverInfo')
        localStorage.removeItem('clientIp')

      } catch (error) {
        console.error('断开连接失败:', error)
      }
    },

    async getStatus() {
      try {
        const res = await api.connection.getStatus(this.sessionId)

        if (res.code === 200) {
          this.connected = res.data.connected
          this.currentDirectory = res.data.current_directory
        }

        return res
      } catch (error) {
        console.error('获取状态失败:', error)
        this.connected = false
      }
    },

    setSessionId(sessionId) {
      this.sessionId = sessionId
      localStorage.setItem('sessionId', sessionId)
    },

    loadFromStorage() {
      const sessionId = localStorage.getItem('sessionId')
      const serverInfoStr = localStorage.getItem('serverInfo')
      const clientIp = localStorage.getItem('clientIp')

      if (sessionId) {
        this.sessionId = sessionId
        if (serverInfoStr) {
          try {
            this.serverInfo = JSON.parse(serverInfoStr)
          } catch (e) {
            console.error('解析serverInfo失败:', e)
          }
        }
        if (clientIp) {
          this.clientIp = clientIp
        }
      }
    }
  }
})
