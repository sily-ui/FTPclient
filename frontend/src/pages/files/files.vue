<template>
  <div class="files-container">
    <a-row :gutter="[16, 16]" class="tools-bar">
      <a-col :xs="24" :sm="12" :md="8" :lg="6">
        <a-input-search
          v-model:value="searchText"
          placeholder="搜索文件..."
          allow-clear
          style="width: 200px"
        />
      </a-col>
      <a-col :xs="24" :sm="12" :md="16" :lg="18">
        <a-space wrap>
          <a-button @click="refreshFiles" :loading="loading">
            <template #icon><ReloadOutlined /></template>
            刷新
          </a-button>
          <a-dropdown>
            <template #overlay>
              <a-menu @click="handleUploadMenuClick">
                <a-menu-item key="file">
                  <FileOutlined />
                  上传文件
                </a-menu-item>
                <a-menu-item key="folder">
                  <FolderOpenOutlined />
                  上传文件夹
                </a-menu-item>
              </a-menu>
            </template>
            <a-button type="primary">
              <UploadOutlined />
              上传
              <DownOutlined />
            </a-button>
          </a-dropdown>
          <a-button type="primary" @click="batchDownload" :disabled="selectedRowKeys.length === 0">
            <template #icon><DownloadOutlined /></template>
            下载{{ selectedRowKeys.length > 0 ? ` (${selectedRowKeys.length})` : '' }}
          </a-button>
          <a-button type="primary" @click="showCreateFolderModal">
            <template #icon><FolderAddOutlined /></template>
            新建文件夹
          </a-button>
          <a-button type="primary" danger @click="batchDelete" :disabled="selectedRowKeys.length === 0">
            <template #icon><DeleteOutlined /></template>
            删除{{ selectedRowKeys.length > 0 ? ` (${selectedRowKeys.length})` : '' }}
          </a-button>
        </a-space>
      </a-col>
    </a-row>

    <!-- 隐藏的文件输入 - 单文件 -->
    <input
      ref="fileInput"
      type="file"
      style="display: none"
      @change="handleFileSelect"
    />

    <!-- 隐藏的文件输入 - 文件夹 -->
    <input
      ref="folderInput"
      type="file"
      style="display: none"
      webkitdirectory
      multiple
      @change="handleFileSelect"
    />

    <a-row :gutter="[16, 16]" class="content-row">
      <a-col :xs="24" :sm="24" :md="18" :lg="18" class="left-column">
        <div class="left-content">
          <a-card title="远程文件" :loading="loading" class="files-card">
            <template #extra>
              <a-button type="text" size="small">{{ remoteFiles.length }} 项</a-button>
            </template>

            <div class="breadcrumb">
              <a-breadcrumb>
                <a-breadcrumb-item @click="goToRoot">
                  <HomeOutlined />
                </a-breadcrumb-item>
                <a-breadcrumb-item v-for="(item, index) in currentPath" :key="index" @click="breadcrumbJump(index)">
                  {{ item }}
                </a-breadcrumb-item>
              </a-breadcrumb>
            </div>

            <a-table
              :columns="columns"
              :data-source="filteredFiles"
              :pagination="false"
              :loading="loading"
              size="small"
              :row-key="record => record.name"
              :row-selection="rowSelection"
              :scroll="{ x: 600, y: 350 }"
            >
              <template #bodyCell="{ column, record }">
                <template v-if="column.key === 'action'">
                  <a-button type="link" size="small" @click="previewFile(record)">
                    <template #icon><EyeOutlined /></template>
                    预览
                  </a-button>
                </template>
                <template v-else-if="column.key === 'name'">
                  <a-button type="link" v-if="record.isdir" @click="enterDirectory(record)">📁 {{ record.name }}</a-button>
                  <span v-else>
                    <component :is="getFileIconComponent(record)" style="margin-right: 6px" />
                    {{ record.name }}
                  </span>
                </template>
                <template v-else-if="column.key === 'size'">
                  {{ formatSize(record.size) }}
                </template>
              </template>
            </a-table>
          </a-card>

          <a-card title="协议时序图" class="audit-card">
            <ProtocolSequenceViewer
              :events="connectionStore.protocolEvents"
              :client-ip="connectionStore.clientIp"
              :server-ip="connectionStore.serverInfo.host"
              :server-port="connectionStore.serverInfo.port"
            />
          </a-card>
        </div>
      </a-col>

      <a-col :xs="24" :sm="24" :md="6" :lg="6" class="right-column">
        <div class="right-sidebar">
          <a-card title="连接信息" class="connection-card">
            <a-descriptions :column="1" size="small" bordered>
              <a-descriptions-item label="状态">
                <a-tag :color="connectionStore.connected ? 'green' : 'red'">
                  {{ connectionStore.connected ? '已连接' : '未连接' }}
                </a-tag>
              </a-descriptions-item>
              <a-descriptions-item label="服务器">
                {{ connectionStore.connected && connectionStore.serverInfo.host
                   ? `${connectionStore.serverInfo.host}:${connectionStore.serverInfo.port}`
                   : '--' }}
              </a-descriptions-item>
              <a-descriptions-item label="用户">
                {{ connectionStore.connected && connectionStore.serverInfo.username
                   ? connectionStore.serverInfo.username
                   : '--' }}
              </a-descriptions-item>
              <a-descriptions-item label="传输模式">
                <a-tag v-if="connectionStore.connected" :color="connectionStore.serverInfo.passive ? 'blue' : 'orange'">
                  {{ connectionStore.serverInfo.passive ? '被动模式 (PASV)' : '主动模式 (PORT)' }}
                </a-tag>
                <span v-else>--</span>
              </a-descriptions-item>
            </a-descriptions>
            <a-button
              v-if="connectionStore.connected"
              danger
              style="margin-top: 16px; width: 100%"
              @click="handleDisconnect"
            >
              <template #icon><LogoutOutlined /></template>
              断开连接
            </a-button>
            <a-button
              v-else
              type="primary"
              style="margin-top: 16px; width: 100%"
              @click="() => router.push('/connect')"
            >
              <template #icon><LinkOutlined /></template>
              前往连接
            </a-button>
          </a-card>

          <a-card title="传输队列" class="transfer-card">
            <a-empty v-if="transferQueue.length === 0" description="等待数据链路建立..." :image="'https://gw.alipayobjects.com/zos/antfincdn/ZHrcdLPrvN/empty.svg'" />

            <div v-else class="transfer-list">
              <div v-for="(task, index) in transferQueue" :key="index" class="transfer-task-item">
                <!-- 顶层：文件名 + 状态 + 百分比 -->
                <div class="task-header-compact">
                  <div class="task-title" :class="{ 'task-title-completed': task.status === 'completed' }">
                    <strong class="task-filename-ellipsis">{{ task.filename }}</strong>
                    <div v-if="task.status === 'completed'" class="task-status-row">
                      <a-tag :color="getTaskStatusColor(task.status)" variant="filled" size="small" class="task-status-tag">
                        <template #icon>
                          <component :is="getTaskStatusIcon(task.status)" />
                        </template>
                        {{ getTaskStatusText(task.status) }}
                      </a-tag>
                      <span class="task-percent">{{ (task.progress || 0).toFixed(1) }}%</span>
                    </div>
                    <a-tag v-else :color="getTaskStatusColor(task.status)" variant="filled" size="small" class="task-status-tag">
                      <template #icon>
                        <component :is="getTaskStatusIcon(task.status)" />
                      </template>
                      {{ getTaskStatusText(task.status) }}
                    </a-tag>
                  </div>
                  <span class="task-percent" v-if="task.status === 'active'">{{ (task.progress || 0).toFixed(1) }}%</span>
                </div>

                <!-- 中层：左侧技术信息 + 右侧操作按钮 -->
                <div class="task-detail-action" v-if="task.status === 'active' || task.status === 'interrupted'">
                  <div class="task-tech-info">
                    <span class="tech-info-item">偏移量: {{ formatBytes(task.transferred || 0) }}</span>
                    <span class="tech-info-item">TCP 窗口: 64KB</span>
                    <span class="tech-info-item">速度: {{ formatSpeed(task.speed) }}</span>
                  </div>
                  <div class="task-action-buttons">
                    <!-- 传输中：显示中断按钮 -->
                    <a-button
                      v-if="task.status === 'active'"
                      size="small"
                      danger
                      type="text"
                      @click="simulateTransferInterrupt(task)"
                      class="action-icon-btn"
                    >
                      <template #icon><CloseCircleOutlined /></template>
                    </a-button>
                    <!-- 已中断：显示继续按钮 -->
                    <a-button
                      v-else-if="task.status === 'interrupted'"
                      size="small"
                      type="primary"
                      @click="resumeTransfer(task)"
                      class="action-icon-btn resume-btn"
                    >
                      <template #icon><SyncOutlined /></template>
                    </a-button>
                  </div>
                </div>

                <!-- 底层：分片网格 + 进度条 -->
                <div class="task-visualization" v-if="task.status === 'active' || task.status === 'completed' || task.status === 'interrupted'">
                  <!-- 分片地图（GitHub 风格 30x30 微型方格） -->
                  <div class="chunk-map-compact">
                    <div
                      v-for="chunkIndex in 900"
                      :key="chunkIndex"
                      :class="['chunk-mini', getChunkStatus(task, chunkIndex - 1)]"
                      :title="`分片 ${chunkIndex - 1}: ${getChunkStatusText(task, chunkIndex - 1)}`"
                    ></div>
                  </div>

                  <!-- 进度条（作为视觉基底） -->
                  <a-progress
                    v-if="task.status === 'active' || task.status === 'interrupted'"
                    :percent="task.progress || 0"
                    :stroke-color="task.status === 'interrupted' ? '#faad14' : { '0%': '#108ee9', '100%': '#52c41a' }"
                    :show-info="false"
                    :stroke-width="4"
                    class="task-progress-bar"
                  />
                </div>
              </div>
            </div>
          </a-card>
        </div>
      </a-col>
    </a-row>
    <!-- 预览模态 -->
    <a-modal v-model:open="imageModalVisible" title="图片预览" width="800" @cancel="imageModalVisible = false">
      <a-image :src="imagePreviewSrc" :preview="false" style="max-width:100%" />
      <template #footer>
        <a-button key="cancel" @click="imageModalVisible = false">取消</a-button>
        <a-button key="download" type="primary" @click="downloadCurrentPreviewFile">下载文件</a-button>
      </template>
    </a-modal>

    <!-- PDF预览模态 -->
    <a-modal v-model:open="pdfModalVisible" title="PDF预览" width="900" @cancel="pdfModalVisible = false">
      <div style="max-height: 700px; overflow-y: auto; background: #525659; padding: 20px;">
        <div ref="pdfContainer" style="display: flex; flex-direction: column; gap: 10px;"></div>
      </div>
      <template #footer>
        <a-button key="cancel" @click="pdfModalVisible = false">取消</a-button>
        <a-button key="download" type="primary" @click="downloadCurrentPreviewFile">下载文件</a-button>
      </template>
    </a-modal>

    <!-- Office文档预览模态（Word） -->
    <a-modal v-model:open="officeModalVisible" title="Word文档预览" width="900" @cancel="officeModalVisible = false">
      <div
        v-html="wordHtmlContent"
        class="word-preview-content"
        style="max-height: 700px; overflow-y: auto; padding: 20px; background: white; border: 1px solid #e8e8e8; border-radius: 4px;"
      ></div>
      <template #footer>
        <a-button key="cancel" @click="officeModalVisible = false">取消</a-button>
        <a-button key="download" type="primary" @click="downloadCurrentPreviewFile">下载文件</a-button>
      </template>
    </a-modal>

    <a-modal v-model:open="textModalVisible" title="文件预览（前 1KB）" width="700" @cancel="textModalVisible = false">
      <pre style="white-space:pre-wrap;max-height:400px;overflow:auto">{{ textPreviewContent }}</pre>
      <template #footer>
        <a-button key="cancel" @click="textModalVisible = false">取消</a-button>
        <a-button key="download" type="primary" @click="downloadCurrentPreviewFile">下载文件</a-button>
      </template>
    </a-modal>

    <!-- 文档文件预览模态 -->
    <a-modal v-model:open="docModalVisible" title="文件信息" width="500" @cancel="docModalVisible = false">
      <a-descriptions :column="1" bordered size="small">
        <a-descriptions-item label="文件名">{{ docPreviewInfo.filename }}</a-descriptions-item>
        <a-descriptions-item label="文件大小">{{ formatSize(docPreviewInfo.size) }}</a-descriptions-item>
        <a-descriptions-item label="文件类型">.{{ docPreviewInfo.ext }}</a-descriptions-item>
        <a-descriptions-item label="预览方式">
          <a-alert message="该文件类型不支持在线预览" description="请下载文件后使用相应的应用程序打开预览" type="info" show-icon />
        </a-descriptions-item>
      </a-descriptions>
      <template #footer>
        <a-button key="cancel" @click="docModalVisible = false">取消</a-button>
        <a-button key="download" type="primary" @click="downloadCurrentPreviewFile">下载文件</a-button>
      </template>
    </a-modal>

    <!-- 新建文件夹模态 -->
    <a-modal
      v-model:open="createFolderModalVisible"
      title="新建文件夹"
      @cancel="createFolderModalVisible = false"
    >
      <a-input
        v-model:value="newFolderName"
        placeholder="请输入文件夹名称"
        @pressEnter="handleCreateFolder"
      />
      <template #footer>
        <a-button @click="createFolderModalVisible = false">取消</a-button>
        <a-button type="primary" @click="handleCreateFolder">完成</a-button>
      </template>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { message, Modal } from 'ant-design-vue'
import mammoth from 'mammoth'
import * as pdfjsLib from 'pdfjs-dist'
// 配置 PDF.js worker - 使用public目录中的本地文件
pdfjsLib.GlobalWorkerOptions.workerSrc = '/pdfjs/pdf.worker.min.mjs'
import {
  ReloadOutlined,
  UploadOutlined,
  DeleteOutlined,
  LogoutOutlined,
  LinkOutlined,
  FileWordOutlined,
  FilePdfOutlined,
  FilePptOutlined,
  FileExcelOutlined,
  FileMarkdownOutlined,
  FileExclamationOutlined,
  FileTextOutlined,
  FileImageOutlined,
  FileGifOutlined,
  FileUnknownOutlined,
  FileZipOutlined,
  FileJpgOutlined,
  CodeOutlined,
  HomeOutlined,
  CheckCircleOutlined,
  SyncOutlined,
  CloseCircleOutlined,
  ClockCircleOutlined,
  DownloadOutlined,
  EyeOutlined,
  CloudDownloadOutlined,
  FileOutlined,
  FolderOpenOutlined,
  DownOutlined,
  FolderAddOutlined
} from '@ant-design/icons-vue'
import { useConnectionStore } from '../../store/connection'
import { useTransferStore } from '../../store/transfer'
import api from '../../api'
import ProtocolSequenceViewer from '../../components/ProtocolSequence/ProtocolSequenceViewer.vue'

const router = useRouter()
const connectionStore = useConnectionStore()
const transferStore = useTransferStore()

// 检查连接状态的辅助函数
const checkConnection = () => {
  if (!connectionStore.sessionId || !connectionStore.connected) {
    Modal.warning({
      title: '需要连接服务器',
      content: '请先连接到FTP服务器后再进行文件操作',
      okText: '前往连接',
      onOk: () => {
        router.push('/connect')
      }
    })
    return false
  }
  return true
}

const loading = ref(false)
const searchText = ref('')
const remoteFiles = ref([])
const currentPath = ref([])
const transferQueue = ref([])
const fileInput = ref(null)
const folderInput = ref(null)

// 过滤后的文件列表（用于搜索）
const filteredFiles = computed(() => {
  if (!searchText.value || searchText.value.trim() === '') {
    return remoteFiles.value
  }

  const keyword = searchText.value.toLowerCase().trim()
  return remoteFiles.value.filter(file => {
    return file.name.toLowerCase().includes(keyword)
  })
})

// 选择和批量操作
const selectedRowKeys = ref([])
const selectedRows = ref([])

const rowSelection = {
  selectedRowKeys: selectedRowKeys,
  onChange: (keys, rows) => {
    selectedRowKeys.value = keys
    selectedRows.value = rows
  }
}

const batchDelete = async () => {
  if (!checkConnection()) return
  if (selectedRows.value.length === 0) return

  // 检查是否包含文件夹
  const hasFolder = selectedRows.value.some(r => r.isdir)
  const folderCount = selectedRows.value.filter(r => r.isdir).length
  const fileCount = selectedRows.value.filter(r => !r.isdir).length

  // 显示确认对话框
  let confirmContent = `确定要删除选中的 ${selectedRows.value.length} 项吗？`
  if (hasFolder) {
    confirmContent += `\n\n包含 ${fileCount} 个文件和 ${folderCount} 个文件夹。\n注意：FTP 协议只能删除空文件夹，如果文件夹内有内容，删除将会失败。`
  }

  const confirmed = await new Promise((resolve) => {
    Modal.confirm({
      title: '批量删除',
      content: confirmContent,
      okText: '确定',
      okType: 'danger',
      cancelText: '取消',
      onOk: () => resolve(true),
      onCancel: () => resolve(false)
    })
  })

  if (!confirmed) {
    return
  }

  try {
    let successCount = 0
    let failCount = 0

    for (const r of selectedRows.value) {
      try {
        await deleteFile(r, true)  // 跳过确认对话框
        successCount++
      } catch (error) {
        failCount++
        console.error(`删除 ${r.name} 失败:`, error)
      }
    }

    selectedRowKeys.value = []
    selectedRows.value = []

    // 批量删除完成后刷新文件列表
    await refreshFiles()

    if (failCount === 0) {
      message.success(`批量删除完成：成功删除 ${successCount} 项`)
    } else {
      message.warning(`批量删除完成：成功 ${successCount} 项，失败 ${failCount} 项`, 5)
    }
  } catch (err) {
    message.error(`批量删除失败: ${err.message}`)
  }
}

const batchDownload = async () => {
  if (!checkConnection()) return
  if (selectedRows.value.length === 0) return
  try {
    for (const r of selectedRows.value) {
      await downloadFile(r)
    }
    selectedRowKeys.value = []
    selectedRows.value = []
    message.success('批量下载任务已发起')
  } catch (err) {
    message.error(`批量下载失败: ${err.message}`)
  }
}

// 预览模态
const imageModalVisible = ref(false)
const imagePreviewSrc = ref('')
const pdfModalVisible = ref(false)
const pdfContainer = ref(null)
const officeModalVisible = ref(false)
const wordHtmlContent = ref('')
const textModalVisible = ref(false)
const textPreviewContent = ref('')
const docModalVisible = ref(false)
const docPreviewInfo = ref({
  filename: '',
  size: 0,
  ext: ''
})
// 当前预览的文件（用于下载）
const currentPreviewFile = ref(null)

// 新建文件夹模态
const createFolderModalVisible = ref(false)
const newFolderName = ref('')

// 审计日志
const auditLogs = ref([])

const pushAudit = (dir, text) => {
  // dir = 'send' | 'recv' | 'error'
  auditLogs.value.push({ dir, text, time: new Date().toLocaleTimeString() })
  if (auditLogs.value.length > 200) auditLogs.value.shift()

  // 同时推送到协议时序图
  if (dir === 'send' || dir === 'recv') {
    const timestamp = Date.now() / 1000 // Unix 时间戳（秒）

    // 解析命令和响应代码
    let protocolEvent = null

    if (dir === 'send') {
      // 发送命令格式：>> CMD args
      const match = text.match(/^>>\s*(\S+)(.*)/)
      if (match) {
        protocolEvent = {
          direction: 'send',
          content: `${match[1]}${match[2]}`.trim(),
          code: null,
          timestamp: timestamp
        }
      }
    } else if (dir === 'recv') {
      // 接收响应格式：<< CODE message 或 << message
      const codeMatch = text.match(/^<<\s*(\d{3})\s*(.*)/)
      if (codeMatch) {
        protocolEvent = {
          direction: 'recv',
          content: codeMatch[2].trim() || text.replace('<<', '').trim(),
          code: codeMatch[1],
          timestamp: timestamp
        }
      } else {
        // 没有响应代码的情况
        protocolEvent = {
          direction: 'recv',
          content: text.replace('<<', '').trim(),
          code: null,
          timestamp: timestamp
        }
      }
    }

    // 推送到 connectionStore
    if (protocolEvent) {
      connectionStore.protocolEvents.push(protocolEvent)
      // 限制长度
      if (connectionStore.protocolEvents.length > 200) {
        connectionStore.protocolEvents.shift()
      }
    }
  }
}

const formatAuditLine = (line) => {
  const color = line.dir === 'send' ? '#9cdcfe' : '#b5cea8'
  return `<span style=\"color:#9a9a9a\">[${line.time}]</span> <span style=\"color:${color}\">${line.text}</span>`
}

const breadcrumbJump = async (index) => {
  currentPath.value = currentPath.value.slice(0, index + 1)
  await refreshFiles()
}

const fileIcon = (record) => {
  if (record.isdir) return '📁'
  const name = record.name || ''
  const ext = name.split('.').pop().toLowerCase()
  switch (ext) {
    case 'pdf':
      return '📕'
    case 'txt':
    case 'md':
      return '📄'
    case 'zip':
    case 'rar':
      return '🗜️'
    case 'png':
    case 'jpg':
    case 'jpeg':
    case 'gif':
      return '🖼️'
    default:
      return '📎'
  }
}

// 文件扩展名到Icon的映射
const fileIconMap = {
  // 文档
  'doc': FileWordOutlined,
  'docx': FileWordOutlined,
  'pdf': FilePdfOutlined,
  'txt': FileTextOutlined,
  'md': FileMarkdownOutlined,
  'log': FileTextOutlined,
  
  // 表格
  'xls': FileExcelOutlined,
  'xlsx': FileExcelOutlined,
  'csv': FileExcelOutlined,
  
  // 演示文稿
  'ppt': FilePptOutlined,
  'pptx': FilePptOutlined,
  
  // 图片
  'jpg': FileJpgOutlined,
  'jpeg': FileImageOutlined,
  'png': FileImageOutlined,
  'gif': FileGifOutlined,
  'bmp': FileImageOutlined,
  'svg': FileImageOutlined,
  'webp': FileImageOutlined,
  
  // 压缩
  'zip': FileZipOutlined,
  'rar': FileZipOutlined,
  '7z': FileZipOutlined,
  'tar': FileZipOutlined,
  'gz': FileZipOutlined,
  
  // 代码
  'js': CodeOutlined,
  'py': CodeOutlined,
  'java': CodeOutlined,
  'html': FileTextOutlined,
  'css': FileTextOutlined,
  'json': FileTextOutlined,
  'xml': FileTextOutlined,
  'sql': FileTextOutlined,
  
  // 默认
  'default': FileUnknownOutlined
}

const getFileIconComponent = (record) => {
  if (record.isdir) return 'span' // 文件夹使用emoji
  const name = record.name || ''
  const ext = name.split('.').pop().toLowerCase()
  return fileIconMap[ext] || FileUnknownOutlined
}

const columns = [
  {
    title: '名称',
    dataIndex: 'name',
    key: 'name',
    width: 200
  },
  {
    title: '大小',
    dataIndex: 'size',
    key: 'size',
    width: 80
  },
  {
    title: '修改时间',
    dataIndex: 'modify',
    key: 'modify',
    width: 135
  },
  {
    title: '操作',
    key: 'action',
    width: 135
  }
]

const formatSize = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i]
}

const refreshFiles = async () => {
  if (!checkConnection()) return

  loading.value = true
  try {
    const path = currentPath.value.length > 0 ? currentPath.value.join('/') : '.'
    console.log('正在加载路径:', path, ', sessionId:', connectionStore.sessionId)
    
    const res = await api.directory.listDirectory({
      session_id: connectionStore.sessionId,
      path: path
    })

    if (res.code === 200 && res.data && res.data.files) {
      console.log('加载了', res.data.files.length, '个文件')
      remoteFiles.value = res.data.files.map(file => ({
        name: file.name,
        size: file.size || 0,
        isdir: file.type === 'directory',
        modify: file.modified || '2025-12-30',
        permissions: file.permissions || '-rw-r--r--',
        owner: file.owner || 'root',
        group: file.group || 'root'
      }))
    } else {
      console.warn('无效的响应:', res)
      remoteFiles.value = []
    }
  } catch (error) {
    console.error('刷新文件列表失败:', error)
    message.error(`刷新文件列表失败: ${error.message}`)
    remoteFiles.value = []
  } finally {
    loading.value = false
  }
}

const enterDirectory = async (dir) => {
  if (!dir.isdir) return
  currentPath.value.push(dir.name)
  await refreshFiles()
}

const goToRoot = async () => {
  currentPath.value = []
  await refreshFiles()
}

const downloadFile = async (file) => {
  if (!checkConnection()) return

  if (file.isdir) {
    message.warning('不能下载文件夹')
    return
  }

  // 构建完整的远程路径
  const remotePath = currentPath.value.length > 0
    ? currentPath.value.join('/') + '/' + file.name
    : file.name

  // 🔑 检测是否有中断的任务（断点续传）
  const interruptedTaskIndex = transferQueue.value.findIndex(
    t => t.filename === file.name && t.status === 'interrupted' && t.type === 'download'
  )

  const shouldResume = interruptedTaskIndex !== -1
  const interruptedTask = shouldResume ? transferQueue.value[interruptedTaskIndex] : null
  const initialOffset = interruptedTask ? (interruptedTask.offset || 0) : 0
  const initialProgress = interruptedTask ? (interruptedTask.progress || 0) : 0

  // 如果检测到断点续传，提示用户
  if (shouldResume) {
    message.info({
      content: `检测到中断任务，将从 ${initialProgress.toFixed(1)}% 继续下载 ${file.name}`,
      duration: 3
    })
    console.log(`🔄 断点续传: ${file.name} (偏移量: ${initialOffset} bytes, 进度: ${initialProgress.toFixed(1)}%)`)

    // 更新中断任务的状态为 active，不创建新任务
    transferQueue.value[interruptedTaskIndex].status = 'active'
    transferQueue.value[interruptedTaskIndex].speed = 0
  }

  // 创建或复用传输ID
  const transferId = shouldResume ? interruptedTask.id : `download_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`

  // 创建 AbortController 用于中断传输
  const abortController = new AbortController()

  // 如果不是恢复传输，添加到transfer store
  if (!shouldResume) {
    transferStore.addTransfer({
      id: transferId,
      filename: file.name,
      type: 'download',
      status: 'active',
      progress: initialProgress,
      speed: 0,
      total_bytes: file.size || 0,  // 保存文件总大小
      transferred_bytes: initialOffset
    })
  }

  // 添加到本地队列或更新现有任务
  let taskIndex = interruptedTaskIndex
  if (shouldResume) {
    // 恢复传输：更新现有任务
    transferQueue.value[taskIndex].abortController = abortController
    transferQueue.value[taskIndex].status = 'active'
  } else {
    // 新传输：添加新任务
    taskIndex = transferQueue.value.length
    const task = {
      id: transferId,
      filename: file.name,
      status: 'active',
      progress: initialProgress,
      type: 'download',
      speed: 0,
      size: file.size || 0,
      offset: initialOffset,
      transferred: initialOffset,
      abortController: abortController  // 🔑 保存 AbortController
    }
    transferQueue.value.push(task)
  }

  // 记录传输速度计算所需的变量
  let lastUpdateTime = Date.now()
  let lastTransferred = initialOffset

  try {
    // 🔑 添加 FTP 协议事件记录
    // 1. TYPE I (设置二进制传输模式)
    pushAudit('send', '>> TYPE I')
    pushAudit('recv', '<< 200 Type set to I')

    // 2. PASV (进入被动模式)
    pushAudit('send', '>> PASV')
    pushAudit('recv', '<< 227 Entering Passive Mode')

    // 3. RETR 命令（下载文件）
    pushAudit('send', `>> RETR ${remotePath}`)
    pushAudit('recv', '<< 150 Opening BINARY mode data connection')

    // 调用下载API（启用断点续传）
    const response = await api.file.downloadFile({
      sessionId: connectionStore.sessionId,
      remotePath: remotePath,
      resume: shouldResume,  // 🔑 根据检测结果启用断点续传
      signal: abortController.signal,  // 🔑 传递 AbortSignal
      onProgress: (progressEvent) => {
        const now = Date.now()
        const timeDiff = (now - lastUpdateTime) / 1000 // 转换为秒

        // 处理不同格式的进度事件
        let progressPercent = 0
        let transferred = 0
        let total = file.size || 0

        if (typeof progressEvent === 'number') {
          // 如果是简单的百分比数字
          progressPercent = progressEvent
          transferred = (progressPercent / 100) * total
        } else if (progressEvent.loaded !== undefined && progressEvent.total !== undefined) {
          // 如果是包含loaded和total的对象
          transferred = progressEvent.loaded
          total = progressEvent.total
          progressPercent = total > 0 ? (transferred / total) * 100 : 0
        }

        // 每100ms更新一次以避免过于频繁的更新
        if (timeDiff >= 0.1) {
          // 计算速度 (bytes/second)
          const bytesDiff = transferred - lastTransferred
          const speed = timeDiff > 0 ? bytesDiff / timeDiff : 0

          // 更新本地队列
          transferQueue.value[taskIndex].progress = progressPercent
          transferQueue.value[taskIndex].speed = speed
          transferQueue.value[taskIndex].transferred = transferred  // 更新已传输字节数

          // 更新transfer store
          transferStore.updateProgress(transferId, {
            progress_percent: progressPercent,
            speed: speed,
            transferred_bytes: transferred,
            total_bytes: total
          })

          // 更新当前下载速度（用于流量图）- 使用 action
          transferStore.updateCurrentDownloadSpeed(Math.round(speed / 1024)) // KB/s

          lastUpdateTime = now
          lastTransferred = transferred
        }
      }
    })

    pushAudit('send', `>> RETR ${remotePath}`)

    // 更新任务状态
    transferQueue.value[taskIndex].status = 'completed'
    transferQueue.value[taskIndex].progress = 100

    // 完成transfer store中的传输
    transferStore.completeTransfer(transferId, true)

    // 🔑 添加传输完成的协议事件
    pushAudit('recv', '<< 226 Transfer complete')

    // 不立即重置速度，让它自然衰减（首页会定时更新）
    // 设置一个延迟重置，给首页时间显示最终速度
    setTimeout(() => {
      transferStore.updateCurrentDownloadSpeed(0)
    }, 2000) // 2秒后重置

    message.success(`下载成功: ${file.name}`)
    pushAudit('recv', `<< Download initiated for ${file.name}`)

  } catch (error) {
    // 🔑 检查是否是用户主动中断
    if (error.name === 'AbortError' || error.message.includes('abort')) {
      console.log(`⏸️ 传输被中断: ${file.name}`)
      // 状态已在 simulateTransferInterrupt 中设置，这里不需要再设置
      return
    }

    // 其他错误
    transferQueue.value[taskIndex].status = 'error'
    transferStore.completeTransfer(transferId, false, error.message)
    transferStore.updateCurrentDownloadSpeed(0)

    message.error(`下载失败: ${error.message}`)
  }
}

const handleUploadMenuClick = ({ key }) => {
  if (key === 'file') {
    // 触发单文件上传
    if (fileInput.value) {
      fileInput.value.click()
    }
  } else if (key === 'folder') {
    // 触发文件夹上传
    if (folderInput.value) {
      folderInput.value.click()
    }
  }
}

const handleFileSelect = async (event) => {
  const files = event.target.files
  if (!files || files.length === 0) return

  // 判断是单文件上传还是文件夹上传
  const isFolderUpload = files.length > 1 || (files[0] && files[0].webkitRelativePath)

  if (isFolderUpload) {
    // 文件夹上传：批量上传所有文件
    message.info(`准备上传 ${files.length} 个文件...`)

    for (let i = 0; i < files.length; i++) {
      const file = files[i]
      // 保留文件的相对路径（webkitRelativePath 包含文件夹名）
      await uploadSingleFile(file, file.webkitRelativePath || file.name)
    }

    message.success(`已完成 ${files.length} 个文件的上传`)

    // 刷新文件列表
    await refreshFiles()
  } else {
    // 单文件上传：直接上传单个文件
    const file = files[0]
    await uploadSingleFile(file, file.name, true)  // 单文件上传显示成功消息

    // 刷新文件列表
    await refreshFiles()
  }

  // 清空文件输入
  if (fileInput.value) {
    fileInput.value.value = ''
  }
  if (folderInput.value) {
    folderInput.value.value = ''
  }
}

// 辅助函数：创建远程目录（如果不存在）
// 用于文件夹上传时自动创建所需的父目录
const ensureRemoteDirectory = async (dirPath) => {
  if (!dirPath || dirPath === '.') return

  try {
    // 尝试创建目录
    await api.directory.createDirectory({
      session_id: connectionStore.sessionId,
      directory_name: dirPath
    })
    console.log(`创建远程目录: ${dirPath}`)
  } catch (error) {
    // 如果目录已存在（409）或其他非致命错误，忽略
    if (error.response && error.response.status === 409) {
      console.log(`目录已存在: ${dirPath}`)
    } else if (error.message && error.message.includes('already exists')) {
      console.log(`目录已存在: ${dirPath}`)
    } else {
      // 记录错误但不抛出，继续上传
      console.warn(`创建目录失败: ${dirPath}`, error.message)
    }
  }
}

const uploadSingleFile = async (file, relativePath = null, showMessage = false) => {
  // 检查是否有有效的会话
  if (!checkConnection()) return

  const fileName = relativePath || file.name
  const remotePath = currentPath.value.length > 0
    ? currentPath.value.join('/') + '/' + fileName
    : fileName

  // 如果是文件夹上传（relativePath包含路径分隔符），需要先创建父目录
  if (relativePath && relativePath.includes('/')) {
    // 提取所有父目录路径
    const pathParts = relativePath.split('/')
    const directories = []

    // 构建需要创建的目录列表（从最外层到最内层）
    for (let i = 0; i < pathParts.length - 1; i++) {
      const dirPath = currentPath.value.length > 0
        ? currentPath.value.join('/') + '/' + pathParts.slice(0, i + 1).join('/')
        : pathParts.slice(0, i + 1).join('/')
      directories.push(dirPath)
    }

    // 依次创建所有父目录
    for (const dir of directories) {
      await ensureRemoteDirectory(dir)
    }
  }

  // 🔑 检测是否有中断的上传任务（断点续传）
  const interruptedTaskIndex = transferQueue.value.findIndex(
    t => t.filename === fileName && t.status === 'interrupted' && t.type === 'upload'
  )

  const shouldResume = interruptedTaskIndex !== -1
  const interruptedTask = shouldResume ? transferQueue.value[interruptedTaskIndex] : null
  const initialOffset = interruptedTask ? (interruptedTask.offset || 0) : 0
  const initialProgress = interruptedTask ? (interruptedTask.progress || 0) : 0

  // 如果检测到断点续传，提示用户
  if (shouldResume) {
    message.info({
      content: `检测到中断任务，将从 ${initialProgress.toFixed(1)}% 继续上传 ${fileName}`,
      duration: 3
    })
    console.log(`🔄 断点续传: ${fileName} (偏移量: ${initialOffset} bytes, 进度: ${initialProgress.toFixed(1)}%)`)

    // 更新中断任务的状态为 active
    transferQueue.value[interruptedTaskIndex].status = 'active'
    transferQueue.value[interruptedTaskIndex].speed = 0
  }

  // 创建或复用传输ID
  const transferId = shouldResume ? interruptedTask.id : `upload_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`

  // 创建 AbortController 用于中断传输
  const abortController = new AbortController()

  // 如果不是恢复传输，添加到transfer store
  if (!shouldResume) {
    transferStore.addTransfer({
      id: transferId,
      filename: fileName,
      type: 'upload',
      status: 'active',
      progress: initialProgress,
      speed: 0,
      total_bytes: file.size || 0,  // 保存文件总大小
      transferred_bytes: initialOffset
    })
  }

  // 添加到本地队列或更新现有任务
  let taskIndex = interruptedTaskIndex
  if (shouldResume) {
    // 恢复传输：更新现有任务
    transferQueue.value[taskIndex].abortController = abortController
    transferQueue.value[taskIndex].status = 'active'
  } else {
    // 新传输：添加新任务
    taskIndex = transferQueue.value.length
    const task = {
      id: transferId,
      filename: fileName,
      status: 'active',
      progress: initialProgress,
      type: 'upload',
      speed: 0,
      size: file.size || 0,
      offset: initialOffset,
      transferred: initialOffset,
      abortController: abortController  // 🔑 保存 AbortController
    }
    transferQueue.value.push(task)
  }

  // 记录传输速度计算所需的变量
  let lastUpdateTime = Date.now()
  let lastTransferred = initialOffset

  try {
    // 🔑 添加 FTP 协议事件记录
    // 1. TYPE I (设置二进制传输模式)
    pushAudit('send', '>> TYPE I')
    pushAudit('recv', '<< 200 Type set to I')

    // 2. PASV (进入被动模式)
    pushAudit('send', '>> PASV')
    pushAudit('recv', '<< 227 Entering Passive Mode')

    // 3. STOR 命令（上传文件）
    pushAudit('send', `>> STOR ${remotePath}`)
    pushAudit('recv', '<< 150 Opening BINARY mode data connection')

    // 调用上传API（启用断点续传）
    const response = await api.file.uploadFile({
      sessionId: connectionStore.sessionId,
      file: file,
      remotePath: remotePath,
      resume: shouldResume,  // 🔑 根据检测结果启用断点续传
      signal: abortController.signal,  // 🔑 传递 AbortSignal
      onProgress: (progressEvent) => {
        const now = Date.now()
        const timeDiff = (now - lastUpdateTime) / 1000 // 转换为秒

        // 处理不同格式的进度事件
        let progressPercent = 0
        let transferred = 0
        let total = file.size

        if (typeof progressEvent === 'number') {
          // 如果是简单的百分比数字
          progressPercent = progressEvent
          transferred = (progressPercent / 100) * total
        } else if (progressEvent.loaded !== undefined && progressEvent.total !== undefined) {
          // 如果是包含loaded和total的对象
          transferred = progressEvent.loaded
          total = progressEvent.total
          progressPercent = total > 0 ? (transferred / total) * 100 : 0
        }

        // 每100ms更新一次以避免过于频繁的更新
        if (timeDiff >= 0.1) {
          // 计算速度 (bytes/second)
          const bytesDiff = transferred - lastTransferred
          const speed = timeDiff > 0 ? bytesDiff / timeDiff : 0

          // 更新本地队列
          transferQueue.value[taskIndex].progress = progressPercent
          transferQueue.value[taskIndex].speed = speed
          transferQueue.value[taskIndex].transferred = transferred  // 更新已传输字节数

          // 更新transfer store
          transferStore.updateProgress(transferId, {
            progress_percent: progressPercent,
            speed: speed,
            transferred_bytes: transferred,
            total_bytes: total
          })

          // 更新当前上传速度（用于流量图）- 使用 action
          transferStore.updateCurrentUploadSpeed(Math.round(speed / 1024)) // KB/s

          lastUpdateTime = now
          lastTransferred = transferred
        }
      }
    })

    // 更新任务状态
    transferQueue.value[taskIndex].status = 'completed'
    transferQueue.value[taskIndex].progress = 100

    // 完成transfer store中的传输
    transferStore.completeTransfer(transferId, true)

    // 🔑 添加传输完成的协议事件
    pushAudit('recv', '<< 226 Transfer complete')

    // 不立即重置速度，让它自然衰减（首页会定时更新）
    // 设置一个延迟重置，给首页时间显示最终速度
    setTimeout(() => {
      transferStore.updateCurrentUploadSpeed(0)
    }, 2000) // 2秒后重置

    // 如果需要显示消息（单文件上传）
    if (showMessage) {
      message.success(`上传成功: ${fileName}`)
    }

    pushAudit('recv', `<< Upload completed for ${fileName}`)
    pushAudit('send', `>> STOR ${remotePath}`)

  } catch (error) {
    // 🔑 检查是否是用户主动中断
    if (error.name === 'AbortError' || error.message.includes('abort')) {
      console.log(`⏸️ 传输被中断: ${fileName}`)
      // 状态已在 simulateTransferInterrupt 中设置，这里不需要再设置
      return
    }

    // 检查是否是网络连接错误（文件可能已经上传成功）
    const isNetworkError = error.message && (
      error.message.includes('10053') ||
      error.message.includes('连接') ||
      error.message.includes('中断') ||
      error.message.includes('abort') ||
      error.message.includes('Network')
    )

    if (isNetworkError) {
      console.warn(`⚠️ 网络错误，文件可能已上传: ${fileName}`)
      message.warning({
        content: `上传遇到网络错误，正在验证文件是否已上传...`,
        duration: 3
      })

      // 等待一下，然后刷新文件列表验证
      setTimeout(async () => {
        try {
          await refreshFiles()
          const uploadedFile = remoteFiles.value.find(f => f.name === fileName && !f.isdir)

          if (uploadedFile) {
            // 文件已存在，标记为成功
            transferQueue.value[taskIndex].status = 'completed'
            transferQueue.value[taskIndex].progress = 100
            transferStore.completeTransfer(transferId, true)
            message.success(`文件已成功上传: ${fileName}`)
            console.log(`✅ 验证成功: ${fileName} 已在服务器上`)
          } else {
            // 文件确实上传失败
            transferQueue.value[taskIndex].status = 'error'
            transferStore.completeTransfer(transferId, false, error.message)
            transferStore.updateCurrentUploadSpeed(0)
            message.error(`上传失败: ${fileName} - ${error.message}`)
          }
        } catch (verifyError) {
          console.error('验证上传失败:', verifyError)
          transferQueue.value[taskIndex].status = 'error'
          transferStore.completeTransfer(transferId, false, error.message)
          transferStore.updateCurrentUploadSpeed(0)
          message.error(`上传失败: ${fileName} - ${error.message}`)
        }
      }, 1000)
    } else {
      // 其他错误
      transferQueue.value[taskIndex].status = 'error'
      transferStore.completeTransfer(transferId, false, error.message)
      transferStore.updateCurrentUploadSpeed(0)
      message.error(`上传失败: ${fileName} - ${error.message}`)
    }
  }
}

const deleteFile = async (file, skipConfirm = false) => {
  if (!checkConnection()) return

  try {
    const remotePath = currentPath.value.length > 0
      ? currentPath.value.join('/') + '/' + file.name
      : file.name

    // 区分文件和文件夹，使用不同的API
    if (file.isdir) {
      // 删除文件夹 - 使用 RMD 命令
      // 提示用户：FTP只能删除空目录
      if (!skipConfirm) {
        const confirmed = await new Promise((resolve) => {
          Modal.confirm({
            title: '删除文件夹',
            content: `确定要删除文件夹 "${file.name}" 吗？注意：FTP 协议只能删除空文件夹。如果文件夹内有文件，删除将会失败。`,
            okText: '确定',
            cancelText: '取消',
            onOk: () => resolve(true),
            onCancel: () => resolve(false)
          })
        })

        if (!confirmed) {
          return
        }
      }

      pushAudit('send', `>> RMD ${remotePath}`)
      await api.directory.removeDirectory({
        session_id: connectionStore.sessionId,
        directory_name: remotePath
      })
      pushAudit('recv', `<< RMD OK ${file.name}`)

      if (!skipConfirm) {
        message.success(`删除文件夹成功: ${file.name}`)
      }
      transferStore.addActivityLog(`删除文件夹: ${file.name} (成功)`)
    } else {
      // 删除文件 - 使用 DELE 命令
      pushAudit('send', `>> DELE ${remotePath}`)
      await api.file.deleteFile({
        session_id: connectionStore.sessionId,
        remote_path: remotePath
      })
      pushAudit('recv', `<< DELE OK ${file.name}`)

      if (!skipConfirm) {
        message.success(`删除文件成功: ${file.name}`)
      }
      transferStore.addActivityLog(`删除文件: ${file.name} (成功)`)
    }

    // 刷新文件列表
    if (!skipConfirm) {
      await refreshFiles()
    }
  } catch (error) {
    const itemType = file.isdir ? '文件夹' : '文件'
    let errorMsg = error.message

    // 特殊处理文件夹删除失败的情况
    if (file.isdir && (errorMsg.includes('Permission denied') || errorMsg.includes('权限'))) {
      errorMsg = '删除失败：文件夹不为空。FTP 协议只能删除空文件夹，请先删除文件夹内的所有文件和子文件夹。'
    }

    if (!skipConfirm) {
      message.error(`删除${itemType}失败: ${errorMsg}`, 8)
    }
    transferStore.addActivityLog(`删除${itemType}: ${file.name} (失败 - ${errorMsg})`)

    // 批量删除时需要抛出错误以便统计失败数量
    if (skipConfirm) {
      throw error
    }
  }
}

const previewFile = async (file) => {
  if (file.isdir) {
    message.warning('无法预览文件夹')
    return
  }

  // 保存当前预览的文件信息，用于下载
  currentPreviewFile.value = file

  const name = file.name || ''
  const ext = name.split('.').pop().toLowerCase()
  const remotePath = currentPath.value.length > 0 ? currentPath.value.join('/') + '/' + file.name : file.name

  // 不支持预览的文件类型（压缩包）
  const unsupportedExt = ['zip', 'rar', '7z', 'tar', 'gz', 'bz2']
  if (unsupportedExt.includes(ext)) {
    message.warning('该文件类型为压缩文件，无法直接预览，请下载打开')
    return
  }

  try {
    // 图片文件
    if (['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'].includes(ext)) {
      imagePreviewSrc.value = `/api/file/preview?session_id=${connectionStore.sessionId}&remote_path=${encodeURIComponent(remotePath)}`
      imageModalVisible.value = true
      pushAudit('send', `>> RETR ${remotePath}`)
      return
    }

    // 文本文件
    if (['txt', 'md', 'log', 'json', 'xml', 'csv', 'js', 'py', 'java', 'html', 'css', 'vue', 'ts', 'jsx', 'tsx'].includes(ext)) {
      const res = await api.file.previewFile({
        session_id: connectionStore.sessionId,
        remote_path: remotePath
      })
      if (res.code === 200 && res.data) {
        textPreviewContent.value = res.data.content || res.data.data || '无法读取文件内容'
        textModalVisible.value = true
        pushAudit('send', `>> RETR ${remotePath} (head)`)
        pushAudit('recv', `<< Preview data received`)
      } else {
        message.error(`预览失败: ${res.message || '未知错误'}`)
      }
      return
    }

    // PDF文件
    if (ext === 'pdf') {
      try {
        // 使用 fetch 获取 PDF 文件
        const pdfUrl = `/api/file/preview?session_id=${connectionStore.sessionId}&remote_path=${encodeURIComponent(remotePath)}`
        const response = await fetch(pdfUrl)

        // 检查响应状态
        if (!response.ok) {
          throw new Error(`HTTP错误: ${response.status}`)
        }

        // 检查Content-Type
        const contentType = response.headers.get('content-type')
        console.log('PDF响应Content-Type:', contentType)

        const arrayBuffer = await response.arrayBuffer()
        console.log('PDF文件大小:', arrayBuffer.byteLength, 'bytes')

        // 检查是否是有效的PDF (PDF文件以 %PDF 开头)
        const uint8Array = new Uint8Array(arrayBuffer)
        const header = String.fromCharCode(...uint8Array.slice(0, 4))
        console.log('文件头:', header)

        if (header !== '%PDF') {
          // 可能是JSON错误响应
          const text = new TextDecoder().decode(arrayBuffer)
          console.error('不是有效的PDF文件，返回内容:', text.substring(0, 200))
          throw new Error('返回的数据不是有效的PDF格式')
        }

        // 使用 PDF.js 加载 PDF
        const loadingTask = pdfjsLib.getDocument({
          data: arrayBuffer,
          cMapUrl: 'https://cdn.jsdelivr.net/npm/pdfjs-dist@3.11.174/cmaps/',
          cMapPacked: true
        })
        const pdf = await loadingTask.promise

        // 清空容器
        pdfModalVisible.value = true
        await new Promise(resolve => setTimeout(resolve, 100)) // 等待模态框渲染

        if (pdfContainer.value) {
          pdfContainer.value.innerHTML = ''

          // 渲染所有页面
          for (let pageNum = 1; pageNum <= pdf.numPages; pageNum++) {
            const page = await pdf.getPage(pageNum)
            const viewport = page.getViewport({ scale: 1.5 })

            // 创建 canvas
            const canvas = document.createElement('canvas')
            const context = canvas.getContext('2d')
            canvas.height = viewport.height
            canvas.width = viewport.width
            canvas.style.maxWidth = '100%'
            canvas.style.height = 'auto'

            // 渲染页面
            await page.render({
              canvasContext: context,
              viewport: viewport
            }).promise

            pdfContainer.value.appendChild(canvas)
          }
        }

        pushAudit('send', `>> RETR ${remotePath}`)
        message.success(`PDF加载成功，共${pdf.numPages}页`)
      } catch (error) {
        message.error(`PDF预览失败: ${error.message}`)
        console.error('PDF preview error:', error)
        pdfModalVisible.value = false
      }
      return
    }

    // Word文件（使用 mammoth.js）
    if (['docx'].includes(ext)) {
      try {
        // 使用 fetch 获取 Word 文件
        const wordUrl = `/api/file/preview?session_id=${connectionStore.sessionId}&remote_path=${encodeURIComponent(remotePath)}`
        const response = await fetch(wordUrl)

        // 检查响应状态
        if (!response.ok) {
          throw new Error(`HTTP错误: ${response.status}`)
        }

        // 检查Content-Type
        const contentType = response.headers.get('content-type')
        console.log('Word响应Content-Type:', contentType)

        const arrayBuffer = await response.arrayBuffer()
        console.log('Word文件大小:', arrayBuffer.byteLength, 'bytes')

        // 检查是否是有效的 DOCX 文件（DOCX 是 ZIP 格式，以 PK 开头）
        const uint8Array = new Uint8Array(arrayBuffer)
        const header = String.fromCharCode(...uint8Array.slice(0, 2))
        console.log('文件头:', header)

        if (header !== 'PK') {
          // 可能是JSON错误响应
          const text = new TextDecoder().decode(arrayBuffer)
          console.error('不是有效的DOCX文件，返回内容:', text.substring(0, 200))
          throw new Error('返回的数据不是有效的DOCX格式')
        }

        // 使用 mammoth 转换为 HTML
        const result = await mammoth.convertToHtml({ arrayBuffer: arrayBuffer })
        wordHtmlContent.value = result.value
        officeModalVisible.value = true

        pushAudit('send', `>> RETR ${remotePath}`)
        message.success('Word文档加载成功')

        if (result.messages.length > 0) {
          console.warn('Mammoth warnings:', result.messages)
        }
      } catch (error) {
        message.error(`Word预览失败: ${error.message}`)
        console.error('Word preview error:', error)
      }
      return
    }

    // 其他 Office 文件（Excel, PowerPoint, 旧版 Word）
    if (['doc', 'xls', 'xlsx', 'ppt', 'pptx'].includes(ext)) {
      docPreviewInfo.value = {
        filename: file.name,
        size: file.size,
        ext: ext
      }
      docModalVisible.value = true
      pushAudit('send', `>> INFO ${remotePath}`)
      message.info(`${ext.toUpperCase()}文件需要下载后使用Office软件打开`)
      return
    }

    // 其他不支持的文件类型
    message.warning('不支持该文件类型预览，请下载后查看')
    pushAudit('error', `不支持预览文件类型: ${ext}`)
  } catch (err) {
    message.error(`预览失败: ${err.message}`)
    pushAudit('error', `预览失败: ${err.message}`)
  }
}

// 下载当前预览的文件
const downloadCurrentPreviewFile = async () => {
  if (!currentPreviewFile.value) {
    message.error('没有可下载的文件')
    return
  }

  // 关闭所有预览模态框
  imageModalVisible.value = false
  pdfModalVisible.value = false
  officeModalVisible.value = false
  textModalVisible.value = false
  docModalVisible.value = false

  // 调用下载函数
  await downloadFile(currentPreviewFile.value)
}

// 显示新建文件夹模态
const showCreateFolderModal = () => {
  newFolderName.value = ''
  createFolderModalVisible.value = true
}

// 创建文件夹
const handleCreateFolder = async () => {
  if (!newFolderName.value || newFolderName.value.trim() === '') {
    message.warning('请输入文件夹名称')
    return
  }

  if (!checkConnection()) return

  try {
    // 构建完整路径
    const folderPath = currentPath.value.length > 0
      ? currentPath.value.join('/') + '/' + newFolderName.value
      : newFolderName.value

    // 调用创建目录API（注意：后端期望的参数名是 directory_name）
    await api.directory.createDirectory({
      session_id: connectionStore.sessionId,
      directory_name: folderPath
    })

    message.success(`文件夹创建成功: ${newFolderName.value}`)
    pushAudit('send', `>> MKD ${folderPath}`)
    pushAudit('recv', `<< MKD OK`)

    // 关闭模态框
    createFolderModalVisible.value = false
    newFolderName.value = ''

    // 刷新文件列表
    await refreshFiles()

    // 添加活动日志
    transferStore.addActivityLog(`创建文件夹: ${newFolderName.value} (成功)`)
  } catch (error) {
    console.error('创建文件夹错误:', error)
    let errorMsg = '创建文件夹失败'

    if (error.response) {
      // 服务器返回了错误响应
      const status = error.response.status
      const data = error.response.data

      if (status === 400) {
        errorMsg = `创建失败: ${data.message || data.error || '服务器拒绝请求 (400 Bad Request)'}`
      } else if (status === 403) {
        errorMsg = '创建失败: 服务器禁止此操作 (权限不足)'
      } else if (status === 500) {
        errorMsg = `创建失败: 服务器内部错误 - ${data.message || data.error || '请稍后重试'}`
      } else {
        errorMsg = `创建失败 (${status}): ${data.message || data.error || error.message}`
      }
    } else if (error.message) {
      errorMsg = `创建失败: ${error.message}`
    }

    message.error(errorMsg, 5) // 显示5秒
    pushAudit('error', `创建文件夹失败: ${errorMsg}`)

    // 添加失败日志
    transferStore.addActivityLog(`创建文件夹: ${newFolderName.value} (失败 - ${errorMsg})`)
  }
}

const handleDisconnect = async () => {
  try {
    // 调用断开连接方法
    await connectionStore.disconnect()
    message.success('已断开连接')

    // 返回连接页面
    router.push('/connect')
  } catch (error) {
    message.error(`断开连接失败: ${error.message}`)
  }
}

// 模拟传输中断（通过强制关闭 Socket）
const simulateTransferInterrupt = (task) => {
  if (!task || !task.id) {
    message.error('无效的任务')
    return
  }

  try {
    // 查找传输队列中的任务索引
    const taskIndex = transferQueue.value.findIndex(t => t.id === task.id)

    if (taskIndex === -1) {
      message.error('未找到传输任务')
      return
    }

    const currentTask = transferQueue.value[taskIndex]

    // 🔑 强制关闭 Socket - 调用 AbortController.abort()
    if (currentTask.abortController) {
      console.log(`🔌 强制关闭 Socket: ${task.filename}`)
      currentTask.abortController.abort()
    } else {
      console.warn(`⚠️ 任务没有 AbortController: ${task.filename}`)
    }

    // 保存中断时的进度信息（用于断点续传）
    const currentTransferred = task.transferred || 0
    const interruptInfo = {
      id: task.id,
      filename: task.filename,
      progress: task.progress || 0,
      transferred: currentTransferred,
      type: task.type,
      timestamp: new Date().toISOString()
    }

    // 🔑 更新任务状态为"已中断"，并保存偏移量供下次续传使用
    transferQueue.value[taskIndex].status = 'interrupted'
    transferQueue.value[taskIndex].offset = currentTransferred  // 保存当前已传输字节数作为偏移量
    transferQueue.value[taskIndex].interruptInfo = interruptInfo

    console.log(`⏸️ 传输已中断: ${task.filename}`)
    console.log(`   - 进度: ${(task.progress || 0).toFixed(1)}%`)
    console.log(`   - 已传输: ${currentTransferred} bytes`)
    console.log(`   - 偏移量已保存，可用于断点续传`)

    // 在transfer store中保存中断状态和断点信息
    if (transferStore.activeTransfers[task.id]) {
      transferStore.interruptTransfer(task.id, {
        ...interruptInfo,
        offset: currentTransferred
      })
    }

    // 重置相关速度指标
    if (task.type === 'upload') {
      transferStore.updateCurrentUploadSpeed(0)
    } else if (task.type === 'download') {
      transferStore.updateCurrentDownloadSpeed(0)
    }

    // 添加活动日志
    transferStore.addActivityLog(
      `中断传输: ${task.filename} (进度: ${(task.progress || 0).toFixed(1)}%)`
    )

    message.warning({
      content: `已中断传输: ${task.filename}，进度已保存为 ${(task.progress || 0).toFixed(1)}%`,
      duration: 3
    })

    console.log('传输中断信息:', interruptInfo)
  } catch (error) {
    console.error('中断失败:', error)
    message.error(`中断失败: ${error.message}`)
  }
}

// 继续传输（从中断位置恢复，无需重新选择文件）
const resumeTransfer = async (task) => {
  if (!task || !task.filename) {
    message.error('无效的任务')
    return
  }

  try {
    // 上传任务需要用户重新选择文件（浏览器安全限制）
    if (task.type === 'upload') {
      message.warning({
        content: `上传续传需要重新选择文件。请使用上传按钮选择文件，系统将自动从 ${(task.progress || 0).toFixed(1)}% 继续上传。`,
        duration: 5
      })
      console.log(`⚠️ 上传续传: ${task.filename} - 需要重新选择文件`)
      console.log(`   - 偏移量: ${task.offset || 0} bytes`)
      console.log(`   - 进度: ${(task.progress || 0).toFixed(1)}%`)
      return
    }

    // 查找对应的文件信息（仅用于下载）
    const file = remoteFiles.value.find(f => f.name === task.filename)

    if (!file && task.type === 'download') {
      message.error('未找到原文件，请刷新文件列表后重试')
      return
    }

    // 🔑 不删除任务，保持在队列中，downloadFile 会自动检测并恢复

    message.info({
      content: `正在从 ${(task.progress || 0).toFixed(1)}% 继续下载 ${task.filename}`,
      duration: 2
    })

    console.log(`▶️ 继续传输: ${task.filename}`)
    console.log(`   - 类型: ${task.type}`)
    console.log(`   - 偏移量: ${task.offset || 0} bytes`)
    console.log(`   - 进度: ${(task.progress || 0).toFixed(1)}%`)

    // 调用下载函数，会自动检测中断任务并从断点续传
    if (task.type === 'download' && file) {
      await downloadFile(file)
    }

  } catch (error) {
    console.error('继续传输失败:', error)
    message.error(`继续传输失败: ${error.message}`)
  }
}

const getTaskColor = (status) => {
  switch (status) {
    case 'active':
      return 'blue'
    case 'completed':
      return 'green'
    case 'error':
      return 'red'
    default:
      return 'gray'
  }
}

// 获取任务状态颜色（用于 Tag 组件）
const getTaskStatusColor = (status) => {
  switch (status) {
    case 'active':
    case 'pending':
      return 'processing'
    case 'completed':
      return 'success'
    case 'error':
      return 'error'
    case 'interrupted':
      return 'error'  // 🔴 红色显示中断状态
    default:
      return 'default'
  }
}

// 获取任务状态图标
const getTaskStatusIcon = (status) => {
  switch (status) {
    case 'active':
      return SyncOutlined
    case 'completed':
      return CheckCircleOutlined
    case 'error':
      return CloseCircleOutlined
    case 'pending':
      return ClockCircleOutlined
    case 'interrupted':
      return CloseCircleOutlined
    default:
      return ClockCircleOutlined
  }
}

// 获取任务状态文本
const getTaskStatusText = (status) => {
  switch (status) {
    case 'active':
      return '传输中'
    case 'completed':
      return '成功'
    case 'error':
      return '失败'
    case 'pending':
      return '等待中'
    case 'interrupted':
      return '已中断'
    default:
      return status
  }
}

// 格式化速度（保留一位小数）
const formatSpeed = (speed) => {
  if (!speed || speed === 0) return '0 KB/s'
  if (speed < 1024) return `${speed.toFixed(1)} KB/s`
  return `${(speed / 1024).toFixed(1)} MB/s`
}

// 格式化字节数（保留一位小数）
const formatBytes = (bytes) => {
  if (!bytes || bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return `${(bytes / Math.pow(k, i)).toFixed(1)} ${sizes[i]}`
}

// 获取分片状态（900个方块，30x30网格）
const getChunkStatus = (task, chunkIndex) => {
  const progress = task.progress || 0
  const offset = task.offset || 0 // 偏移量（续传）
  const totalSize = task.size || task.total_bytes || 0 // 优先使用 size，其次 total_bytes
  const TOTAL_CHUNKS = 900 // 30x30 网格

  // 如果没有文件大小信息，无法计算分片状态
  if (totalSize === 0) {
    // 根据进度估算
    const estimatedChunkIndex = Math.floor((progress / 100) * TOTAL_CHUNKS)
    if (chunkIndex < estimatedChunkIndex) {
      return 'completed'
    } else if (task.status === 'active' && chunkIndex >= estimatedChunkIndex && chunkIndex < estimatedChunkIndex + 5) {
      return 'writing'
    } else {
      return 'pending'
    }
  }

  // 计算偏移量对应的起始分片索引（已传输的字节数）
  const offsetChunkIndex = Math.floor((offset / totalSize) * TOTAL_CHUNKS)

  // 计算当前进度对应的分片索引
  const currentChunkIndex = Math.floor((progress / 100) * TOTAL_CHUNKS)

  // 对于中断的任务，只显示已经传输的部分
  if (task.status === 'interrupted') {
    // 使用偏移量来确定已完成的分片
    if (chunkIndex < offsetChunkIndex) {
      return 'completed'
    } else {
      return 'pending'
    }
  }

  // 如果有偏移量，且当前分片在偏移量之前，标记为已完成（绿色）
  if (offset > 0 && chunkIndex < offsetChunkIndex) {
    return 'completed'
  }

  // 当前进度已经传输的分片
  if (chunkIndex < currentChunkIndex) {
    return 'completed'
  }

  // 正在写入的分片（闪烁亮绿）- 取当前分片后面5个
  if (task.status === 'active' && chunkIndex >= currentChunkIndex && chunkIndex < currentChunkIndex + 5) {
    return 'writing'
  }

  // 正在传输的分片（蓝色渐变）
  if (chunkIndex === currentChunkIndex && task.status === 'active') {
    return 'transferring'
  }

  // 模拟校验失败的分片（随机，仅作演示）
  // 实际应用中应该从后端获取失败的分片信息
  if (task.failedChunks && task.failedChunks.includes(chunkIndex)) {
    return 'failed'
  }

  // 待传输的分片（灰色）
  return 'pending'
}

// 获取分片状态文本
const getChunkStatusText = (task, chunkIndex) => {
  const status = getChunkStatus(task, chunkIndex)
  switch (status) {
    case 'completed':
      return '已完成'
    case 'writing':
      return '正在写入'
    case 'transferring':
      return '传输中'
    case 'failed':
      return '校验失败'
    case 'pending':
      return '待传输'
    default:
      return '未知'
  }
}

// 页面挂载时自动列载文件列表
onMounted(async () => {
  console.log('Files页面已挂载，sessionId:', connectionStore.sessionId)

  // 从 localStorage 恢复 transfer store 的队列（处理页面刷新的情况）
  console.log('[Files] 尝试从 localStorage 恢复传输队列...')
  const restored = transferStore.loadQueueFromStorage()
  if (restored) {
    console.log('[Files] 成功从 localStorage 恢复队列')
  }

  // 从 store 恢复传输队列到本地（处理页面切换的情况）
  console.log('[Files] 检查是否有需要恢复的传输任务...')
  const interruptedOrActiveTransfers = transferStore.queue.filter(t =>
    t.status === 'interrupted' || t.status === 'active' || t.status === 'pending'
  )

  if (interruptedOrActiveTransfers.length > 0) {
    console.log(`[Files] 发现 ${interruptedOrActiveTransfers.length} 个需要恢复的传输任务`)

    // 先加载文件列表以便验证远程文件（只有在有中断任务需要验证时才加载）
    let filesLoaded = false
    const needsValidation = interruptedOrActiveTransfers.some(
      t => t.status === 'interrupted' && t.type === 'upload'
    )

    if (needsValidation && connectionStore.sessionId) {
      try {
        await refreshFiles()
        filesLoaded = true
        console.log('[Files] 已加载文件列表用于验证中断任务')
      } catch (error) {
        console.error('加载文件列表失败:', error)
      }
    }

    // 验证并恢复任务
    for (const transfer of interruptedOrActiveTransfers) {
      // 对于中断的上传任务，检查远程文件是否已经存在
      if (transfer.status === 'interrupted' && transfer.type === 'upload' && filesLoaded) {
        const fileName = transfer.filename
        const existingFile = remoteFiles.value.find(f => f.name === fileName && !f.isdir)

        if (existingFile) {
          // 文件已存在，检查大小是否匹配
          const remoteSize = existingFile.size
          const expectedSize = transfer.total_bytes || transfer.interruptInfo?.total_bytes || 0

          // 如果远程文件大小 >= 期望大小，说明上传已完成
          if (expectedSize > 0 && remoteSize >= expectedSize) {
            console.log(`[Files] 文件 ${fileName} 已存在且完整，清除中断任务`)
            transferStore.removeTransfer(transfer.id)
            continue // 跳过恢复此任务
          } else {
            console.log(`[Files] 文件 ${fileName} 已存在但不完整 (${remoteSize}/${expectedSize})，保留续传任务`)
          }
        }
      }

      // 恢复到本地队列
      const restoredTask = {
        ...transfer,
        abortController: null // AbortController 无法跨页面恢复
      }
      transferQueue.value.push(restoredTask)
      console.log(`[Files] 已恢复任务: ${transfer.filename} (状态: ${transfer.status}, 进度: ${transfer.progress}%)`)
    }

    // 清理已完成的任务
    transferStore.cleanupCompletedTasks()
  } else {
    console.log('[Files] 没有需要恢复的传输任务')
  }

  if (connectionStore.sessionId) {
    try {
      // 确保 WebSocket 已连接并加入房间（处理页面刷新的情况）
      const ws = await import('../../utils/websocket')
      console.log('[Files] WebSocket 连接状态:', ws.default.connected)

      // 注册协议事件监听器（防止页面刷新后监听器丢失）
      const eventHandler = (data) => {
        console.log('[Files] ✅ 收到 protocol_event:', data)
        connectionStore.protocolEvents.push(data)
        if (connectionStore.protocolEvents.length > 200) {
          connectionStore.protocolEvents.shift()
        }
        console.log('[Files] protocolEvents 长度:', connectionStore.protocolEvents.length)
      }

      // 移除旧监听器，添加新监听器
      ws.default.off('protocol_event', eventHandler)
      ws.default.on('protocol_event', eventHandler)
      console.log('[Files] ✅ 已注册 protocol_event 监听器')

      // 监听所有事件（调试用）
      if (ws.default.socket) {
        ws.default.socket.onAny((eventName, ...args) => {
          console.log('[Files] 收到 WebSocket 事件:', eventName, args)
        })
      }

      const ensureRoomJoined = () => {
        if (ws.default.connected) {
          ws.default.emit('join_room', { room: `session_${connectionStore.sessionId}` })
          console.log('[Files] 📨 重新加入房间:', `session_${connectionStore.sessionId}`)
        } else {
          console.log('[Files] ⏳ WebSocket 未连接，等待连接后加入房间...')
          if (ws.default.socket) {
            ws.default.socket.once('connect', () => {
              console.log('[Files] ✅ WebSocket 已连接，加入房间')
              ws.default.emit('join_room', { room: `session_${connectionStore.sessionId}` })
              console.log('[Files] 📨 加入房间:', `session_${connectionStore.sessionId}`)
            })
          }
        }
      }

      ensureRoomJoined()

      console.log('开始加载文件列表...')
      await refreshFiles()
      console.log('文件列表加载成功')
      console.log('[调试] 当前 protocolEvents 长度:', connectionStore.protocolEvents.length)
      console.log('[调试] clientIp:', connectionStore.clientIp)
    } catch (error) {
      console.error('加载文件列表失败:', error)
      message.error(`加载文件列表失败: ${error.message}`)
    }
  } else {
    console.warn('sessionId不存在，无法加载文件列表')
  }
})
</script>

<style scoped>
.files-container {
  padding: 0 24px 24px 24px;
  background: #f8fafc;
  min-height: 100vh;
  overflow-y: auto;
  max-height: 100vh;
}

.tools-bar {
  margin-top: 20px;
  margin-bottom: 16px;
}

.tools-bar :deep(.ant-row) {
  margin-left: 0 !important;
  margin-right: 0 !important;
}

.tools-bar :deep(.ant-col:first-child) {
  padding-left: 0 !important;
}

.tools-bar :deep(.ant-col:last-child) {
  padding-right: 0 !important;
}

.content-row {
  margin-left: 0 !important;
  margin-right: 0 !important;
}

.content-row :deep(.ant-col:first-child) {
  padding-left: 0 !important;
}

.content-row :deep(.ant-col:last-child) {
  padding-right: 0 !important;
}

/* 按钮基础样式 */
:deep(.ant-btn) {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 36px;
  padding: 0 20px;
  font-size: 14px;
  font-weight: 500;
  border-radius: 6px;
  white-space: nowrap;
}

/* 按钮图标 */
:deep(.ant-btn .anticon) {
  font-size: 18px;
}

.breadcrumb {
  margin-bottom: 12px;
  padding: 10px 12px;
  background: #f0f2f5;
  border-radius: 6px;
  border: 1px solid #e8e8e8;
}

:deep(.ant-card) {
  background: white;
  border-radius: 16px;
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.03), 0 1px 6px -1px rgba(0, 0, 0, 0.02);
  border: 1px solid #edf2f7;
}

:deep(.ant-card-body) {
  padding: 20px;
}

/* 卡片标题样式 */
:deep(.ant-card-head) {
  border-radius: 16px 16px 0 0;
  padding: 16px 20px;
  background: #fafbfc;
  border-bottom: 1px solid #edf2f7;
}

:deep(.ant-card-head-title) {
  font-size: 16px;
  font-weight: 600;
  color: rgba(0, 0, 0, 0.88);
}

:deep(.ant-table) {
  font-size: 14px;
}

/* 表格表头样式 - 极淡灰 */
:deep(.ant-table-thead > tr > th) {
  background: #f8fafc;
  border-bottom: 1px solid #edf2f7;
  color: rgba(0, 0, 0, 0.75);
  font-weight: 600;
  font-size: 13px;
}

:deep(.ant-table-tbody > tr > td) {
  border-bottom: 1px solid #f0f2f5;
}

:deep(.ant-table-tbody > tr:hover > td) {
  background: #fafbfc;
}

:deep(.ant-button-link) {
  padding: 0;
}

/* 输入搜索框 */
:deep(.ant-input-affix-wrapper),
:deep(.ant-input) {
  height: 40px;
  font-size: 14px;
}

.audit-log {
  font-family: Consolas, Monaco, 'Courier New', monospace;
  font-size: 12px;
  line-height: 1.6;
  color: rgba(0, 0, 0, 0.88);
  padding: 0;
  margin: 0;
}

.audit-line {
  margin: 0;
  padding: 0;
  color: rgba(0, 0, 0, 0.88);
  white-space: pre-wrap;
  word-break: break-all;
  font-size: 12px;
  line-height: 1.6;
  text-indent: 0;
}

/* 右侧边栏布局 */
.right-sidebar {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 右侧列取消固定定位，跟随滚动 */
.right-column {
  display: flex;
  flex-direction: column;
}

/* 左侧列正常滚动 */
.left-column {
  display: flex;
  flex-direction: column;
}

/* 连接信息卡片 - 白色网格线风格（与传输队列一致） */
.connection-card {
  flex-shrink: 0;
  min-height: 350px;
  border-radius: 12px;
  background: #ffffff;
  border: 1px solid #edf2f7;
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.03), 0 1px 6px -1px rgba(0, 0, 0, 0.02);
  position: relative;
  display: flex;
  flex-direction: column;
}

/* 网格纹理 */
.connection-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image:
    linear-gradient(rgba(0, 0, 0, 0.02) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0, 0, 0, 0.02) 1px, transparent 1px);
  background-size: 20px 20px;
  pointer-events: none;
  z-index: 0;
  border-radius: 12px;
}

.connection-card :deep(.ant-card-body) {
  padding: 16px;
  background: transparent;
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  flex: 1;
}

.connection-card :deep(.ant-descriptions),
.connection-card :deep(.ant-btn) {
  width: 100%;
}

.connection-card :deep(.ant-card-head) {
  background: #fafbfc;
  border-bottom: 1px solid #edf2f7;
  position: relative;
  z-index: 1;
  min-height: 56px;
  padding: 12px 16px;
}

.connection-card :deep(.ant-card-head-title) {
  color: rgba(0, 0, 0, 0.88);
  font-weight: 600;
  font-size: 16px;
  line-height: 1.5;
}

/* 连接信息描述项样式 */
.connection-card :deep(.ant-descriptions-item-label) {
  color: rgba(0, 0, 0, 0.65);
  font-weight: 500;
}

.connection-card :deep(.ant-descriptions-item-content) {
  color: rgba(0, 0, 0, 0.88);
}

.connection-card :deep(.ant-descriptions-row) {
  border-bottom-color: #f0f2f5;
}

.connection-card :deep(.ant-tag) {
  background: #f6ffed;
  border-color: #b7eb8f;
  color: #52c41a;
}

.connection-card :deep(.ant-btn-danger) {
  margin-top: 16px;
  width: 100%;
}

/* 左侧内容布局 */
.left-content {
  display: flex;
  flex-direction: column;
  height: 100%;
  gap: 16px;
}

.files-card {
  flex-shrink: 0;
  min-height: 350px;
  border-radius: 16px;
}

.files-card :deep(.ant-card-body) {
  padding: 16px;
}

.files-card :deep(.ant-card-head) {
  background: #fafbfc;
  border-bottom: 1px solid #edf2f7;
  position: relative;
  z-index: 1;
  min-height: 56px;
  padding: 12px 16px;
}

.files-card :deep(.ant-card-head-title) {
  color: rgba(0, 0, 0, 0.88);
  font-weight: 600;
  font-size: 16px;
  line-height: 1.5;
}

/* 传输队列卡片 - 白色网格线风格 */
.transfer-card {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 350px;
  border-radius: 12px;
  background: #ffffff;
  border: 1px solid #edf2f7;
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.03), 0 1px 6px -1px rgba(0, 0, 0, 0.02);
  position: relative;
  overflow: hidden;
}

/* 网格纹理 */
.transfer-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image:
    linear-gradient(rgba(0, 0, 0, 0.02) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0, 0, 0, 0.02) 1px, transparent 1px);
  background-size: 20px 20px;
  pointer-events: none;
  z-index: 0;
  border-radius: 12px;
}

.transfer-card :deep(.ant-card-body) {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 16px;
  background: transparent;
  position: relative;
  z-index: 1;
}

/* 传输队列卡片滚动条 */
.transfer-card :deep(.ant-card-body)::-webkit-scrollbar {
  width: 6px;
}

.transfer-card :deep(.ant-card-body)::-webkit-scrollbar-track {
  background: #f8fafc;
  border-radius: 3px;
}

.transfer-card :deep(.ant-card-body)::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 3px;
  transition: background 0.3s ease;
}

.transfer-card :deep(.ant-card-body)::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}

.transfer-card :deep(.ant-card-head) {
  background: #fafbfc;
  border-bottom: 1px solid #edf2f7;
  position: relative;
  z-index: 1;
  min-height: 56px;
  padding: 12px 16px;
}

.transfer-card :deep(.ant-card-head-title) {
  color: rgba(0, 0, 0, 0.88);
  font-weight: 600;
  font-size: 16px;
  line-height: 1.5;
}

/* 传输队列空状态 */
.transfer-card :deep(.ant-empty) {
  position: relative;
  z-index: 1;
}

.transfer-card :deep(.ant-empty-image),
.transfer-card :deep(.ant-empty-description) {
  position: relative;
  z-index: 1;
}

/* 传输列表 */
.transfer-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 传输任务项 - 紧凑布局 */
.transfer-task-item {
  padding: 12px 14px;
  background: #fafafa;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.transfer-task-item:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  border-color: #d9d9d9;
}

/* 顶层：文件名 + 状态 + 百分比 */
.task-header-compact {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.task-title {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
  min-width: 0;
}

.task-title-completed {
  flex-direction: column;
  align-items: flex-start;
  gap: 6px;
}

.task-status-row {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
}

.task-filename-ellipsis {
  font-size: 13px;
  color: rgba(0, 0, 0, 0.88);
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 180px;
}

.task-status-tag {
  flex-shrink: 0;
}

.task-percent {
  font-size: 14px;
  color: #1677ff;
  font-weight: 600;
  flex-shrink: 0;
  margin-left: 8px;
}

/* 中层：技术信息 + 操作按钮 */
.task-detail-action {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  padding: 6px 10px;
  background: #fff;
  border-radius: 4px;
  border: 1px solid #f0f0f0;
}

.task-tech-info {
  display: flex;
  gap: 12px;
  align-items: center;
  flex: 1;
}

.tech-info-item {
  font-size: 11px;
  color: rgba(0, 0, 0, 0.45);
  font-weight: 400;
}

.task-action-buttons {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
}

.action-icon-btn {
  width: 28px;
  height: 28px;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
  transition: all 0.3s ease;
}

.action-icon-btn:hover {
  transform: translateY(-1px);
}

.resume-btn {
  box-shadow: 0 2px 6px rgba(22, 119, 255, 0.3);
}

.resume-btn:hover {
  box-shadow: 0 4px 10px rgba(22, 119, 255, 0.4);
}

/* 底层：可视化（分片网格 + 进度条） */
.task-visualization {
  margin-top: 8px;
}

/* 分片地图 - GitHub Contribution 风格 30x30 微型方格 */
.chunk-map-compact {
  display: grid;
  grid-template-columns: repeat(30, 1fr);
  gap: 2px;
  padding: 10px;
  background: #fafbfc;
  border-radius: 8px;
  border: 1px solid #e8e8e8;
  margin-bottom: 8px;
  max-width: 100%;
  overflow: hidden;
}

.chunk-mini {
  width: 6px;
  height: 6px;
  border-radius: 1px;
  transition: all 0.15s ease;
  cursor: pointer;
}

/* 待传输 - 极淡灰色（类似 GitHub 的空格子） */
.chunk-mini.pending {
  background: #ebedf0;
  border: 1px solid #e1e4e8;
}

.chunk-mini.pending:hover {
  background: #d1d5da;
  transform: scale(1.2);
}

/* 已完成 - 绿色（类似 GitHub 的活跃绿） */
.chunk-mini.completed {
  background: #40c463;
  border: 1px solid #30a14e;
}

.chunk-mini.completed:hover {
  background: #30a14e;
  transform: scale(1.2);
  box-shadow: 0 0 4px rgba(64, 196, 99, 0.6);
}

/* 正在写入 - 闪烁亮绿 */
.chunk-mini.writing {
  background: #7ee787;
  border: 1px solid #40c463;
  animation: blink-write 0.8s ease-in-out infinite;
  box-shadow: 0 0 6px rgba(126, 231, 135, 0.8);
}

@keyframes blink-write {
  0%, 100% {
    opacity: 1;
    transform: scale(1);
    background: #7ee787;
  }
  50% {
    opacity: 0.6;
    transform: scale(1.15);
    background: #a8f0b0;
  }
}

/* 传输中 - 蓝色渐变（传输缓冲区） */
.chunk-mini.transferring {
  background: linear-gradient(135deg, #1677ff 0%, #69b1ff 100%);
  border: 1px solid #1677ff;
  animation: pulse-mini 1.2s ease-in-out infinite;
  box-shadow: 0 0 5px rgba(22, 119, 255, 0.5);
}

@keyframes pulse-mini {
  0%, 100% {
    opacity: 1;
    transform: scale(1);
  }
  50% {
    opacity: 0.75;
    transform: scale(1.1);
  }
}

/* 校验失败 - 红色 */
.chunk-mini.failed {
  background: #ff4d4f;
  border: 1px solid #cf1322;
  animation: shake 0.5s ease-in-out;
}

.chunk-mini.failed:hover {
  background: #cf1322;
  transform: scale(1.2);
  box-shadow: 0 0 6px rgba(255, 77, 79, 0.8);
}

@keyframes shake {
  0%, 100% {
    transform: translateX(0);
  }
  25% {
    transform: translateX(-2px);
  }
  75% {
    transform: translateX(2px);
  }
}

/* 进度条 - 作为视觉基底 */
.task-progress-bar {
  margin-top: 2px;
}

.task-progress-bar :deep(.ant-progress-bg) {
  height: 4px !important;
}


/* 协议时序图卡片 - 白色网格线风格（与其他卡片一致） */
.audit-card {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 500px;
  max-height: 500px;
  border-radius: 12px;
  background: #ffffff;
  border: 1px solid #edf2f7;
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.03), 0 1px 6px -1px rgba(0, 0, 0, 0.02);
  position: relative;
}

/* 网格纹理 */
.audit-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image:
    linear-gradient(rgba(0, 0, 0, 0.02) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0, 0, 0, 0.02) 1px, transparent 1px);
  background-size: 20px 20px;
  pointer-events: none;
  z-index: 0;
  border-radius: 12px;
}

.audit-card :deep(.ant-card-body) {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  height: 100%;
  padding: 16px;
  background: transparent;
  position: relative;
  z-index: 1;
}

.audit-card :deep(.ant-card-head) {
  background: #fafbfc;
  border-bottom: 1px solid #edf2f7;
  position: relative;
  z-index: 1;
  min-height: 56px;
  padding: 12px 16px;
}

.audit-card :deep(.ant-card-head-title) {
  color: rgba(0, 0, 0, 0.88);
  font-weight: 600;
  font-size: 16px;
  line-height: 1.5;
}

/* 面包屑样式优化 */
.breadcrumb :deep(.ant-breadcrumb-link) {
  cursor: pointer;
  transition: color 0.3s;
}

.breadcrumb :deep(.ant-breadcrumb-link:hover) {
  color: #1677ff;
}

/* Word 文档预览样式 */
:deep(.word-preview-content) {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  line-height: 1.6;
  color: #333;
}

:deep(.word-preview-content p) {
  margin: 0.5em 0;
}

:deep(.word-preview-content h1) {
  font-size: 2em;
  margin: 0.67em 0;
  font-weight: bold;
}

:deep(.word-preview-content h2) {
  font-size: 1.5em;
  margin: 0.75em 0;
  font-weight: bold;
}

:deep(.word-preview-content h3) {
  font-size: 1.17em;
  margin: 0.83em 0;
  font-weight: bold;
}

:deep(.word-preview-content ul),
:deep(.word-preview-content ol) {
  margin: 1em 0;
  padding-left: 2em;
}

:deep(.word-preview-content table) {
  border-collapse: collapse;
  width: 100%;
  margin: 1em 0;
}

:deep(.word-preview-content table td),
:deep(.word-preview-content table th) {
  border: 1px solid #ddd;
  padding: 8px;
}

:deep(.word-preview-content table th) {
  background-color: #f2f2f2;
  font-weight: bold;
}

:deep(.word-preview-content img) {
  max-width: 100%;
  height: auto;
}

/* 响应式布局 - 小屏幕优化 */
@media (max-width: 768px) {
  .right-sidebar {
    margin-top: 16px;
  }

  .audit-card {
    height: 400px;
    max-height: 400px;
  }

  .transfer-card {
    max-height: 250px;
  }

  :deep(.ant-btn) {
    height: 32px;
    padding: 0 16px;
    font-size: 13px;
  }

  .breadcrumb {
    padding: 8px 10px;
  }
}

/* 中等屏幕优化 */
@media (min-width: 769px) and (max-width: 1024px) {
  .audit-card {
    height: 450px;
    max-height: 450px;
  }
}

</style>
