/**
 * 文件状态管理
 */

import { defineStore } from 'pinia'
import api from '../api'
import { useConnectionStore } from './connection'

export const useFilesStore = defineStore('files', {
  state: () => ({
    remoteFiles: [],
    selectedFiles: [],
    currentPath: '/',
    loading: false
  }),

  getters: {
    hasSelectedFiles: (state) => state.selectedFiles.length > 0
  },

  actions: {
    async loadFiles(path) {
      const connectionStore = useConnectionStore()

      if (!connectionStore.sessionId) {
        throw new Error('未连接到服务器')
      }

      this.loading = true

      try {
        const res = await api.directory.listDirectory({
          session_id: connectionStore.sessionId,
          path: path || this.currentPath
        })

        if (res.code === 200) {
          this.remoteFiles = res.data.files
          this.currentPath = res.data.path
        } else {
          throw new Error(res.message)
        }
      } catch (error) {
        console.error('加载文件列表失败:', error)
        throw error
      } finally {
        this.loading = false
      }
    },

    async changeDirectory(path) {
      const connectionStore = useConnectionStore()

      try {
        const res = await api.directory.changeDirectory({
          session_id: connectionStore.sessionId,
          path
        })

        if (res.code === 200) {
          this.currentPath = res.data.current_directory
          await this.loadFiles()
        } else {
          throw new Error(res.message)
        }
      } catch (error) {
        console.error('切换目录失败:', error)
        throw error
      }
    },

    async createDirectory(directoryName) {
      const connectionStore = useConnectionStore()

      try {
        const res = await api.directory.createDirectory({
          session_id: connectionStore.sessionId,
          directory_name: directoryName
        })

        if (res.code === 200) {
          await this.loadFiles()
        } else {
          throw new Error(res.message)
        }
      } catch (error) {
        console.error('创建目录失败:', error)
        throw error
      }
    },

    async deleteFile(remotePath) {
      const connectionStore = useConnectionStore()

      try {
        const res = await api.file.deleteFile({
          session_id: connectionStore.sessionId,
          remote_path: remotePath
        })

        if (res.code === 200) {
          await this.loadFiles()
        } else {
          throw new Error(res.message)
        }
      } catch (error) {
        console.error('删除文件失败:', error)
        throw error
      }
    },

    async renameFile(oldName, newName) {
      const connectionStore = useConnectionStore()

      try {
        const res = await api.file.renameFile({
          session_id: connectionStore.sessionId,
          old_name: oldName,
          new_name: newName
        })

        if (res.code === 200) {
          await this.loadFiles()
        } else {
          throw new Error(res.message)
        }
      } catch (error) {
        console.error('重命名文件失败:', error)
        throw error
      }
    },

    selectFile(file) {
      const index = this.selectedFiles.findIndex(f => f.name === file.name)

      if (index > -1) {
        this.selectedFiles.splice(index, 1)
      } else {
        this.selectedFiles.push(file)
      }
    },

    clearSelection() {
      this.selectedFiles = []
    },

    isFileSelected(file) {
      return this.selectedFiles.some(f => f.name === file.name)
    }
  }
})
