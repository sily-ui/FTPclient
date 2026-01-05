/**
 * 传输状态管理
 */

import { defineStore } from 'pinia'
import api from '../api'
import { useConnectionStore } from './connection'
import websocket from '../utils/websocket'

export const useTransferStore = defineStore('transfer', {
  state: () => ({
    queue: [],
    activeTransfers: {},
    activityLogs: [], // 活动日志
    currentUpload: 0, // 当前上传速度(KB/s)
    currentDownload: 0, // 当前下载速度(KB/s)
    overallProgress: 0, // 总体进度
    eta: '00:00:00' // 预计剩余时间
  }),

  getters: {
    hasActiveTransfers: (state) => Object.keys(state.activeTransfers).length > 0,
    getTransfer: (state) => (id) => state.activeTransfers[id],
    pendingTransfers: (state) => state.queue.filter(t => t.status === 'pending'),
    activeTransfersList: (state) => state.queue.filter(t => t.status === 'active'),
    completedTransfers: (state) => state.queue.filter(t => t.status === 'completed'),
    uploadCount: (state) => state.queue.filter(t => t.type === 'upload' && t.status === 'completed').length,
    downloadCount: (state) => state.queue.filter(t => t.type === 'download' && t.status === 'completed').length,
    totalTransfers: (state) => state.queue.filter(t => t.status === 'completed').length,
    recentActivities: (state) => state.activityLogs.slice(-20), // 最近20条活动
    getCurrentUpload: (state) => state.currentUpload,
    getCurrentDownload: (state) => state.currentDownload,
    getOverallProgress: (state) => state.overallProgress,
    getEta: (state) => state.eta
  },

  actions: {
    addTransfer(transfer) {
      const newTransfer = {
        id: transfer.id || Date.now().toString(),
        filename: transfer.filename,
        type: transfer.type,
        status: 'pending',
        progress: 0,
        speed: 0,
        estimatedTime: 0,
        ...transfer
      }

      this.queue.push(newTransfer)
      this.activeTransfers[newTransfer.id] = newTransfer

      // 持久化到存储
      this.saveQueueToStorage()

      return newTransfer.id
    },

    updateProgress(transferId, progress) {
      const transfer = this.activeTransfers[transferId]

      if (transfer) {
        // 同时保存 progress 和 progress_percent 字段以兼容不同页面的使用
        const progressPercent = progress.progress_percent || progress
        transfer.progress = progressPercent
        transfer.progress_percent = progressPercent
        transfer.speed = progress.speed || 0
        transfer.estimatedTime = progress.estimated_time || 0
        transfer.transferred_bytes = progress.transferred_bytes || 0
        transfer.total_bytes = progress.total_bytes || 0

        // 更新队列中的对应项
        const index = this.queue.findIndex(t => t.id === transferId)
        if (index > -1) {
          this.queue[index] = { ...transfer }
        }
      }
    },

    completeTransfer(transferId, success = true, error = null) {
      const transfer = this.activeTransfers[transferId]

      if (transfer) {
        transfer.status = success ? 'completed' : 'error'
        transfer.progress = success ? 100 : transfer.progress
        transfer.error = error

        // 更新队列中的对应项
        const index = this.queue.findIndex(t => t.id === transferId)
        if (index > -1) {
          this.queue[index] = { ...transfer }
        }

        // 记录活动日志
        const action = transfer.type === 'upload' ? '上传' : '下载'
        const status = success ? '成功' : '失败'
        this.addActivityLog(`${action}文件: ${transfer.filename} (${status})`)

        // 移除活动传输
        delete this.activeTransfers[transferId]

        // 持久化到存储
        this.saveQueueToStorage()
      }
    },

    cancelTransfer(transferId) {
      const transfer = this.activeTransfers[transferId]

      if (transfer) {
        transfer.status = 'cancelled'

        // 更新队列中的对应项
        const index = this.queue.findIndex(t => t.id === transferId)
        if (index > -1) {
          this.queue[index] = { ...transfer }
        }

        // 移除活动传输
        delete this.activeTransfers[transferId]

        // 持久化到存储
        this.saveQueueToStorage()
      }
    },

    interruptTransfer(transferId, interruptInfo = {}) {
      const transfer = this.activeTransfers[transferId]

      if (transfer) {
        transfer.status = 'interrupted'
        transfer.offset = interruptInfo.offset || interruptInfo.transferred || 0
        transfer.transferred = interruptInfo.transferred || interruptInfo.offset || 0
        transfer.interruptInfo = interruptInfo

        // 更新队列中的对应项
        const index = this.queue.findIndex(t => t.id === transferId)
        if (index > -1) {
          this.queue[index] = { ...transfer }
        }

        // 移除活动传输（中断后不再是活跃状态）
        delete this.activeTransfers[transferId]

        // 持久化到存储
        this.saveQueueToStorage()
      }
    },

    removeTransfer(transferId) {
      const index = this.queue.findIndex(t => t.id === transferId)

      if (index > -1) {
        this.queue.splice(index, 1)
      }

      delete this.activeTransfers[transferId]

      // 持久化到存储
      this.saveQueueToStorage()
    },

    clearCompleted() {
      this.queue = this.queue.filter(t => t.status !== 'completed')

      // 持久化到存储
      this.saveQueueToStorage()
    },

    addActivityLog(text) {
      const now = new Date()
      const time = now.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
      this.activityLogs.push({ time, text })
      // 保持最多100条日志
      if (this.activityLogs.length > 100) {
        this.activityLogs.shift()
      }
    },

    async uploadFile(filePath, remotePath, resume = false) {
      const connectionStore = useConnectionStore()
      const filename = filePath.split('/').pop()
      const transferId = this.addTransfer({
        filename,
        type: 'upload'
      })

      try {
        // 开始传输
        this.activeTransfers[transferId].status = 'active'
        this.addActivityLog(`开始上传: ${filename}`)

        const res = await api.file.uploadFile({
          sessionId: connectionStore.sessionId,
          filePath,
          remotePath,
          resume,
          onProgress: (progress) => {
            this.updateProgress(transferId, { progress_percent: progress })
          }
        })

        this.completeTransfer(transferId, true)
        return res
      } catch (error) {
        this.completeTransfer(transferId, false, error.message)
        throw error
      }
    },

    async downloadFile(remotePath, resume = false) {
      const connectionStore = useConnectionStore()
      const filename = remotePath.split('/').pop()
      const transferId = this.addTransfer({
        filename,
        type: 'download'
      })

      try {
        // 开始传输
        this.activeTransfers[transferId].status = 'active'
        this.addActivityLog(`开始下载: ${filename}`)

        const filePath = await api.file.downloadFile({
          sessionId: connectionStore.sessionId,
          remotePath,
          resume,
          onProgress: (progress) => {
            this.updateProgress(transferId, { progress_percent: progress })
          }
        })

        this.completeTransfer(transferId, true)
        return filePath
      } catch (error) {
        this.completeTransfer(transferId, false, error.message)
        throw error
      }
    },

    // 初始化WebSocket事件监听
    initWebSocketListeners() {
      // 监听传输进度更新
      websocket.on('transfer_progress', (data) => {
        this.handleTransferProgress(data)
      })

      // 监听传输完成
      websocket.on('transfer_complete', (data) => {
        this.handleTransferComplete(data)
      })

      // 监听传输错误
      websocket.on('transfer_error', (data) => {
        this.handleTransferError(data)
      })
    },

    // 处理传输进度更新
    handleTransferProgress(data) {
      const { id, progress_percent, speed, estimated_time, transferred_bytes, total_bytes, type } = data
      
      // 更新传输进度
      this.updateProgress(id, {
        progress_percent,
        speed: Math.round(speed / 1024), // 转换为KB/s
        estimated_time
      })

      // 更新当前速度
      if (type === 'upload') {
        this.currentUpload = Math.round(speed / 1024)
      } else if (type === 'download') {
        this.currentDownload = Math.round(speed / 1024)
      }
    },

    // 处理传输完成
    handleTransferComplete(data) {
      const { id, success, error } = data
      this.completeTransfer(id, success, error)
      
      // 重置相关速度
      const transfer = this.activeTransfers[id]
      if (transfer && transfer.type === 'upload') {
        this.currentUpload = 0
      } else if (transfer && transfer.type === 'download') {
        this.currentDownload = 0
      }
    },

    // 处理传输错误
    handleTransferError(data) {
      const { id, error } = data
      this.completeTransfer(id, false, error)
      
      // 重置相关速度
      const transfer = this.activeTransfers[id]
      if (transfer && transfer.type === 'upload') {
        this.currentUpload = 0
      } else if (transfer && transfer.type === 'download') {
        this.currentDownload = 0
      }
    },

    // 订阅传输进度
    subscribeTransfer(transferId) {
      websocket.emit('subscribe_transfer', { transfer_id: transferId })
    },

    // 取消订阅传输进度
    unsubscribeTransfer(transferId) {
      websocket.emit('unsubscribe_transfer', { transfer_id: transferId })
    },

    // 获取所有传输任务
    async fetchAllTransfers() {
      try {
        const response = await api.transfer.getTransferList()
        const transfers = response.data.transfers

        // 更新队列
        this.queue = transfers

        // 更新活跃传输
        this.activeTransfers = {}
        transfers.forEach(transfer => {
          if (['pending', 'active'].includes(transfer.status)) {
            this.activeTransfers[transfer.id] = transfer
          }
        })

        return transfers
      } catch (error) {
        console.error('获取传输列表失败:', error)
        throw error
      }
    },

    // 更新当前上传速度
    updateCurrentUploadSpeed(speed) {
      this.currentUpload = speed
    },

    // 更新当前下载速度
    updateCurrentDownloadSpeed(speed) {
      this.currentDownload = speed
    },

    // 持久化队列到 localStorage
    saveQueueToStorage() {
      try {
        const queueData = {
          queue: this.queue,
          activityLogs: this.activityLogs,
          timestamp: Date.now()
        }
        localStorage.setItem('transferQueue', JSON.stringify(queueData))
      } catch (error) {
        console.error('保存传输队列失败:', error)
      }
    },

    // 从 localStorage 恢复队列
    loadQueueFromStorage() {
      try {
        const queueDataStr = localStorage.getItem('transferQueue')
        if (queueDataStr) {
          const queueData = JSON.parse(queueDataStr)

          // 检查数据是否过期（超过24小时）
          const now = Date.now()
          const timestamp = queueData.timestamp || 0
          const ageHours = (now - timestamp) / (1000 * 60 * 60)

          if (ageHours > 24) {
            console.log('[TransferStore] 队列数据已过期，清除')
            localStorage.removeItem('transferQueue')
            return false
          }

          // 恢复队列和日志
          this.queue = queueData.queue || []
          this.activityLogs = queueData.activityLogs || []

          // 恢复活跃传输
          this.activeTransfers = {}
          this.queue.forEach(transfer => {
            if (['pending', 'active', 'interrupted'].includes(transfer.status)) {
              this.activeTransfers[transfer.id] = transfer
            }
          })

          console.log(`[TransferStore] 从存储恢复了 ${this.queue.length} 个传输任务`)
          return true
        }
        return false
      } catch (error) {
        console.error('恢复传输队列失败:', error)
        return false
      }
    },

    // 清除已完成的任务并更新存储
    cleanupCompletedTasks() {
      const beforeCount = this.queue.length
      this.queue = this.queue.filter(t =>
        t.status !== 'completed' && t.status !== 'cancelled'
      )
      const afterCount = this.queue.length

      if (beforeCount !== afterCount) {
        console.log(`[TransferStore] 清理了 ${beforeCount - afterCount} 个已完成任务`)
        this.saveQueueToStorage()
      }
    }
  }
})
