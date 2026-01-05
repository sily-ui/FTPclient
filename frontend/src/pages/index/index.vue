<template>
  <div class="index-container">
    <!-- 功能特性 Banner -->
    <div class="features-banner">
      <div class="banner-content">
        <!-- 左侧：Welcome Area -->
        <div class="welcome-area">
          <h1 class="banner-title">FTP 传输助手</h1>
          <p class="banner-subtitle">专业的文件传输解决方案，支持断点续传和多线程加速</p>
          <div class="features-grid">
            <div class="feature-item">
              <FileOutlined class="feature-item-icon" />
              <span class="feature-item-text">文件传输</span>
            </div>
            <div class="feature-item">
              <RocketOutlined class="feature-item-icon" />
              <span class="feature-item-text">高效传输</span>
            </div>
            <div class="feature-item">
              <SafetyOutlined class="feature-item-icon" />
              <span class="feature-item-text">安全连接</span>
            </div>
            <div class="feature-item">
              <ReloadOutlined class="feature-item-icon" />
              <span class="feature-item-text">断点续传</span>
            </div>
          </div>
        </div>

        <!-- 右侧：Action Area -->
        <div class="action-area">
          <a-button type="primary" size="large" class="connect-button" @click="handleConnect">
            <template #icon><LoginOutlined /></template>
            <span class="button-text">开始连接</span>
          </a-button>
        </div>
      </div>
    </div>

    <!-- 状态中心 -->
    <div class="status-center-container">
      <div class="status-center">
        <!-- 左侧：连接区 -->
        <div class="status-section connection-section">
          <div class="section-header">
            <component
              :is="signalIcon"
              :class="['signal-icon', signalStrengthClass]"
            />
            <span class="section-title">连接状态</span>
          </div>
          <div class="connection-details">
            <div class="server-header">
              <div class="server-name">{{ serverName }}</div>
              <div class="connection-status" :class="{ 'connected': connectionStatus }">
                <span class="status-dot"></span>
                {{ connectionStatus ? '在线' : '离线' }}
              </div>
            </div>
            <div class="connection-info-grid">
              <div class="info-item">
                <span class="info-label">IP</span>
                <span class="info-value">{{ serverHost }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">端口</span>
                <span class="info-value">{{ serverPort }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">协议</span>
                <span class="info-value">{{ ftpProtocol }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">加密</span>
                <span class="info-value" :class="tlsEncryptionClass">{{ tlsEncryption }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 中间：实时流量吞吐引擎 -->
        <div class="status-section transfer-section">
          <div class="section-header">
            <SyncOutlined :spin="hasActiveTransfers" class="section-icon" />
            <span class="section-title">实时流量吞吐引擎</span>
            <div class="session-total">
              <span class="session-label">Session Total:</span>
              <span class="session-value">{{ formatBytes(sessionTotalBytes) }}</span>
            </div>
          </div>
          <div class="traffic-engine">
            <canvas ref="waveformCanvas" class="waveform-canvas"></canvas>
            <div class="speed-indicators">
              <div class="speed-indicator upload">
                <UploadOutlined class="speed-icon" />
                <span class="speed-label">上传</span>
                <span class="speed-value">{{ currentUploadValue }} KB/s</span>
              </div>
              <div class="speed-indicator download">
                <DownloadOutlined class="speed-icon" />
                <span class="speed-label">下载</span>
                <span class="speed-value">{{ currentDownloadValue }} KB/s</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 右侧：计数区 -->
        <div class="status-section counter-section">
          <div class="section-header">
            <DatabaseOutlined class="section-icon" />
            <span class="section-title">数量统计</span>
          </div>
          <div class="counter-row">
            <div class="counter-item">
              <CloudUploadOutlined class="counter-icon upload-icon" />
              <div class="counter-content">
                <div class="counter-label">上传次数</div>
                <div class="counter-value">{{ uploadCount }}</div>
              </div>
            </div>
            <div class="counter-item">
              <CloudDownloadOutlined class="counter-icon download-icon" />
              <div class="counter-content">
                <div class="counter-label">下载次数</div>
                <div class="counter-value">{{ downloadCount }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 内容区域 -->
    <a-row :gutter="[16, 16]" class="content-section">
      <!-- 最近动态 -->
      <a-col :xs="24" :sm="24" :md="6" :lg="6">
        <a-card title="最近动态" :bordered="false" class="content-card activity-card">
          <div class="activity-list">
            <div v-for="(item, idx) in recentActivities" :key="idx" class="activity-item">
              <div class="activity-time">{{ item.time }}</div>
              <div class="activity-text">{{ item.text }}</div>
            </div>
            <div v-if="recentActivities.length === 0" class="empty-state">
              <a-empty description="暂无活动" />
            </div>
          </div>
        </a-card>
      </a-col>

      <!-- 协议运行深度监控 -->
      <a-col :xs="24" :sm="24" :md="18" :lg="18">
        <ProtocolMonitoring />
      </a-col>
    </a-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { LoginOutlined, FileOutlined, RocketOutlined, SafetyOutlined, ReloadOutlined, DatabaseOutlined, CloudUploadOutlined, CloudDownloadOutlined, SignalFilled, WifiOutlined, SyncOutlined, UploadOutlined, DownloadOutlined } from '@ant-design/icons-vue'
import { useConnectionStore } from '../../store/connection'
import { useTransferStore } from '../../store/transfer'
import websocket from '../../utils/websocket'
import ProtocolMonitoring from '../../components/ProtocolMonitoring.vue'

const router = useRouter()
const connectionStore = useConnectionStore()
const transferStore = useTransferStore()

// 安全地初始化WebSocket监听器
try {
  websocket.connect()
  transferStore.initWebSocketListeners()
} catch (error) {
  console.error('WebSocket初始化失败:', error)
}

// 计算接连来自 connection store
const connectionStatus = computed(() => connectionStore.connected)

// 统计信息来自 transfer store
const fileCount = computed(() => transferStore.totalTransfers)
const uploadCount = computed(() => transferStore.uploadCount)
const downloadCount = computed(() => transferStore.downloadCount)

// 状态中心 - 连接区
const pingLatency = ref(45) // 模拟ping延迟（毫秒）
const serverName = computed(() => {
  if (connectionStore.connected && connectionStore.serverInfo?.host) {
    return `FTP 服务器 @ ${connectionStore.serverInfo.host}`
  }
  return '未连接'
})

const serverHost = computed(() => {
  if (connectionStore.connected && connectionStore.serverInfo?.host) {
    return connectionStore.serverInfo.host
  }
  return '--'
})

const serverPort = computed(() => {
  if (connectionStore.connected && connectionStore.serverInfo?.port) {
    return connectionStore.serverInfo.port
  }
  return connectionStore.connected ? '21' : '--'
})

const ftpProtocol = computed(() => {
  if (connectionStore.connected) {
    return 'FTP/1.0'
  }
  return '--'
})

const tlsEncryption = computed(() => {
  if (connectionStore.connected) {
    // 这里可以根据实际的TLS状态来判断
    // 暂时模拟显示
    return connectionStore.serverInfo?.tls ? 'TLS 1.3' : 'None'
  }
  return '--'
})

const tlsEncryptionClass = computed(() => {
  if (connectionStore.connected && connectionStore.serverInfo?.tls) {
    return 'tls-enabled'
  }
  return ''
})

const serverIp = computed(() => {
  if (connectionStore.connected && connectionStore.serverInfo?.host) {
    return `${connectionStore.serverInfo.host}:${connectionStore.serverInfo.port || 21}`
  }
  return '--'
})

// 信号强度基于延迟
const signalStrengthClass = computed(() => {
  const latency = pingLatency.value
  if (latency < 50) return 'excellent' // < 50ms
  if (latency < 100) return 'good'      // 50-100ms
  if (latency < 200) return 'fair'      // 100-200ms
  return 'poor'                          // > 200ms
})

const signalIcon = computed(() => {
  return connectionStore.connected ? SignalFilled : WifiOutlined
})

// 状态中心 - 传输任务区
const hasActiveTransfers = computed(() => {
  return Object.keys(transferStore.activeTransfers).length > 0
})

// 会话累计字节数
const sessionTotalBytes = ref(0)

// 格式化字节数
const formatBytes = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return (bytes / Math.pow(k, i)).toFixed(2) + ' ' + sizes[i]
}

// Canvas 波形绘制
const waveformCanvas = ref(null)
const waveformData = ref([]) // 存储过去30秒的流量数据
const maxDataPoints = 30 // 30秒，每秒一个数据点

// 绘制波形
const drawWaveform = () => {
  const canvas = waveformCanvas.value
  if (!canvas) return

  const ctx = canvas.getContext('2d')
  const width = canvas.width
  const height = canvas.height

  // 清空画布
  ctx.fillStyle = 'rgba(26, 31, 46, 0.5)'
  ctx.fillRect(0, 0, width, height)

  // 绘制网格
  ctx.strokeStyle = 'rgba(255, 255, 255, 0.05)'
  ctx.lineWidth = 1
  for (let i = 0; i < 6; i++) {
    const y = (height / 5) * i
    ctx.beginPath()
    ctx.moveTo(0, y)
    ctx.lineTo(width, y)
    ctx.stroke()
  }

  if (waveformData.value.length === 0) return

  // 找到最大值用于缩放
  const maxValue = Math.max(...waveformData.value.map(d => d.upload + d.download), 100)

  // 绘制上传速度曲线
  ctx.strokeStyle = '#1677ff'
  ctx.lineWidth = 2
  ctx.beginPath()
  waveformData.value.forEach((data, index) => {
    const x = (width / maxDataPoints) * index
    const y = height - (data.upload / maxValue) * height
    if (index === 0) {
      ctx.moveTo(x, y)
    } else {
      ctx.lineTo(x, y)
    }
  })
  ctx.stroke()

  // 绘制下载速度曲线
  ctx.strokeStyle = '#52c41a'
  ctx.lineWidth = 2
  ctx.beginPath()
  waveformData.value.forEach((data, index) => {
    const x = (width / maxDataPoints) * index
    const y = height - (data.download / maxValue) * height
    if (index === 0) {
      ctx.moveTo(x, y)
    } else {
      ctx.lineTo(x, y)
    }
  })
  ctx.stroke()

  // 绘制填充区域
  ctx.fillStyle = 'rgba(22, 119, 255, 0.1)'
  ctx.beginPath()
  waveformData.value.forEach((data, index) => {
    const x = (width / maxDataPoints) * index
    const y = height - (data.upload / maxValue) * height
    if (index === 0) {
      ctx.moveTo(x, height)
      ctx.lineTo(x, y)
    } else {
      ctx.lineTo(x, y)
    }
  })
  ctx.lineTo(width, height)
  ctx.closePath()
  ctx.fill()

  ctx.fillStyle = 'rgba(82, 196, 26, 0.1)'
  ctx.beginPath()
  waveformData.value.forEach((data, index) => {
    const x = (width / maxDataPoints) * index
    const y = height - (data.download / maxValue) * height
    if (index === 0) {
      ctx.moveTo(x, height)
      ctx.lineTo(x, y)
    } else {
      ctx.lineTo(x, y)
    }
  })
  ctx.lineTo(width, height)
  ctx.closePath()
  ctx.fill()
}

// 更新波形数据
const updateWaveformData = () => {
  const newData = {
    upload: currentUploadValue.value,
    download: currentDownloadValue.value
  }

  waveformData.value.push(newData)

  // 限制数据点数量
  if (waveformData.value.length > maxDataPoints) {
    waveformData.value.shift()
  }

  // 更新会话累计字节数
  sessionTotalBytes.value += (newData.upload + newData.download) * 1024 // 转换为字节

  drawWaveform()
}

const formatProgress = (percent) => {
  return `${percent.toFixed(1)}%`
}

const handleConnect = () => {
  router.push('/connect')
}

// 使用传输存储中的实际数据
const currentUpload = computed(() => transferStore.getCurrentUpload)
const currentDownload = computed(() => transferStore.getCurrentDownload)
const overallProgress = computed(() => transferStore.getOverallProgress)
const eta = computed(() => transferStore.getEta)

// 如果需要修改这些值，可以创建响应式引用
// 但通常我们直接使用store中的值
const currentUploadValue = ref(0)
const currentDownloadValue = ref(0)
const overallProgressValue = ref(0)
const etaValue = ref('00:00:00')

// 监听store中的值变化并更新本地引用
watch(() => transferStore.getCurrentUpload, (newVal) => {
  currentUploadValue.value = newVal
})

watch(() => transferStore.getCurrentDownload, (newVal) => {
  currentDownloadValue.value = newVal
})

watch(() => transferStore.getOverallProgress, (newVal) => {
  overallProgressValue.value = newVal
})

watch(() => transferStore.getEta, (newVal) => {
  etaValue.value = newVal
})

// 最近动态 - 使用 transferStore 中的活动日志
const recentActivities = computed(() => transferStore.recentActivities)

// 定时更新流量数据
let trafficUpdateInterval = null

onMounted(async () => {

  // 使用nextTick确保DOM已经渲染
  await nextTick()

  // 初始化 Canvas
  if (waveformCanvas.value) {
    try {
      const canvas = waveformCanvas.value
      // 设置 canvas 尺寸
      const container = canvas.parentElement
      if (container) {
        canvas.width = container.clientWidth || 600
        canvas.height = 80 // 设置高度为80px

        // 初始化波形数据
        for (let i = 0; i < maxDataPoints; i++) {
          waveformData.value.push({ upload: 0, download: 0 })
        }
        drawWaveform()
      }
    } catch (error) {
      console.error('Canvas初始化失败:', error)
    }
  }

  // 启动定时更新流量数据
  trafficUpdateInterval = setInterval(() => {
    try {
      updateWaveformData()
    } catch (error) {
      console.error('更新流量数据失败:', error)
    }
  }, 1000) // 每1秒更新一次

  // 添加快捷键监听 Alt + C
  const handleKeyDown = (event) => {
    if (event.altKey && (event.key === 'c' || event.key === 'C')) {
      event.preventDefault()
      handleConnect()
    }
  }
  window.addEventListener('keydown', handleKeyDown)

  // 保存清理函数
  window._handleKeyDown = handleKeyDown

  // 监听窗口大小变化，重新绘制 Canvas
  const handleResize = () => {
    if (waveformCanvas.value) {
      try {
        const canvas = waveformCanvas.value
        const container = canvas.parentElement
        if (container) {
          canvas.width = container.clientWidth || 600
          canvas.height = 80
          drawWaveform()
        }
      } catch (error) {
        console.error('Canvas resize失败:', error)
      }
    }
  }
  window.addEventListener('resize', handleResize)
  window._handleResize = handleResize
})

onBeforeUnmount(() => {
  // 不要断开WebSocket连接，因为其他页面可能还在使用
  // websocket.disconnect()

  // 清理定时器
  if (trafficUpdateInterval) {
    clearInterval(trafficUpdateInterval)
  }

  // 清理快捷键监听
  if (window._handleKeyDown) {
    window.removeEventListener('keydown', window._handleKeyDown)
    delete window._handleKeyDown
  }

  // 清理resize监听
  if (window._handleResize) {
    window.removeEventListener('resize', window._handleResize)
    delete window._handleResize
  }
})
</script>

<style scoped>
.index-container {
  padding: 0 24px 24px 24px;
  background: #f8fafc;
  min-height: 80vh;
}

/* 功能特性 Banner */
.features-banner {
  margin-bottom: 20px;
  margin-top: 20px;
  background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
  border-radius: 12px;
  overflow: hidden;
  position: relative;
}

/* 网格纹理 */
.features-banner::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.03) 1px, transparent 1px);
  background-size: 20px 20px;
  pointer-events: none;
}

.banner-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 32px;
  gap: 32px;
  position: relative;
  z-index: 1;
}

/* 左侧：Welcome Area */
.welcome-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.banner-title {
  font-size: 24px;
  font-weight: 700;
  color: #fff;
  margin: 0;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
  letter-spacing: 0.5px;
}

.banner-subtitle {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.7);
  margin: 0;
  line-height: 1.5;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
  margin-top: 4px;
}

.feature-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
  padding: 6px 10px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 6px;
}

.feature-item-icon {
  font-size: 16px;
  color: #60a5fa;
}

.feature-item-text {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.85);
  font-weight: 500;
}

/* 右侧：Action Area */
.action-area {
  flex-shrink: 0;
}

.connect-button {
  display: flex;
  align-items: center;
  gap: 12px;
  height: 56px;
  padding: 0 32px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 8px;
  background: linear-gradient(135deg, #1677ff 0%, #0ea5e9 100%);
  border: none;
  box-shadow: 0 4px 16px rgba(22, 119, 255, 0.3);
}

.connect-button:hover {
  background: linear-gradient(135deg, #1677ff 0%, #0ea5e9 100%);
  opacity: 0.95;
}

.button-text {
  font-size: 16px;
}

.button-shortcut {
  margin-left: 8px;
  padding: 4px 8px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.95);
  font-family: 'Courier New', monospace;
}

/* 响应式：Banner */
@media (max-width: 968px) {
  .banner-content {
    flex-direction: column;
    align-items: flex-start;
    padding: 24px 28px;
    gap: 24px;
  }

  .features-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .action-area {
    width: 100%;
  }

  .connect-button {
    width: 100%;
    justify-content: center;
  }
}

/* 状态中心 - 路由器风格 */
.status-center-container {
  margin-bottom: 20px;
}

.status-center {
  display: flex;
  background: linear-gradient(135deg, #1a1f2e 0%, #2d3748 100%);
  border-radius: 10px;
  padding: 12px 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15),
              inset 0 1px 0 rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.1);
  gap: 20px;
  position: relative;
  overflow: hidden;
}

.status-center::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(90deg,
    transparent 0%,
    rgba(255, 255, 255, 0.2) 50%,
    transparent 100%);
}

.status-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 4px;
}

.section-title {
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.8px;
  color: rgba(255, 255, 255, 0.6);
}

.section-icon {
  font-size: 16px;
  color: #1677ff;
}

/* 左侧：连接区 */
.connection-section {
  border-right: 1px solid rgba(237, 242, 247, 0.1);
  padding-right: 20px;
  min-width: 200px;
  position: relative;
}

.connection-section::after {
  content: '';
  position: absolute;
  right: -1px;
  top: 10%;
  bottom: 10%;
  width: 1px;
  background: linear-gradient(to bottom,
    transparent 0%,
    rgba(255, 255, 255, 0.15) 50%,
    transparent 100%);
}

.signal-icon {
  font-size: 14px;
  transition: all 0.3s ease;
}

.signal-icon.excellent {
  color: #52c41a;
  filter: drop-shadow(0 0 4px rgba(82, 196, 26, 0.5));
}

.signal-icon.good {
  color: #73d13d;
}

.signal-icon.fair {
  color: #faad14;
}

.signal-icon.poor {
  color: #ff4d4f;
  animation: blink-signal 2s ease-in-out infinite;
}

@keyframes blink-signal {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.connection-details {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.server-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

.server-name {
  font-size: 13px;
  font-weight: 600;
  color: #fff;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3);
}

.connection-info-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 6px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 4px 8px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 4px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.info-label {
  font-size: 8px;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.5);
  letter-spacing: 0.5px;
  text-transform: uppercase;
}

.info-value {
  font-size: 11px;
  font-family: 'Courier New', monospace;
  color: rgba(255, 255, 255, 0.85);
  font-weight: 600;
  letter-spacing: 0.3px;
}

.info-value.tls-enabled {
  color: #52c41a;
}

.server-ip {
  font-size: 11px;
  font-family: 'Courier New', monospace;
  color: rgba(255, 255, 255, 0.7);
  letter-spacing: 0.5px;
}

.connection-status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 10px;
  color: rgba(255, 255, 255, 0.5);
  padding: 3px 8px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 4px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.connection-status.connected {
  color: #52c41a;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.3);
}

.connection-status.connected .status-dot {
  background: #52c41a;
  box-shadow: 0 0 8px rgba(82, 196, 26, 0.6);
  animation: pulse-dot 2s ease-in-out infinite;
}

@keyframes pulse-dot {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.2); opacity: 0.8; }
}

/* 中间：实时流量吞吐引擎 */
.transfer-section {
  border-right: 1px solid rgba(237, 242, 247, 0.1);
  padding-right: 20px;
  flex: 1.5;
  position: relative;
}

.transfer-section::after {
  content: '';
  position: absolute;
  right: -1px;
  top: 10%;
  bottom: 10%;
  width: 1px;
  background: linear-gradient(to bottom,
    transparent 0%,
    rgba(255, 255, 255, 0.15) 50%,
    transparent 100%);
}

.transfer-section .section-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  position: relative;
}

.session-total {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  background: rgba(255, 255, 255, 0.08);
  border-radius: 4px;
  border: 1px solid rgba(255, 255, 255, 0.15);
}

.session-label {
  font-size: 9px;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.6);
  letter-spacing: 0.5px;
}

.session-value {
  font-size: 12px;
  font-weight: 700;
  color: #52c41a;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.2);
}

.traffic-engine {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.waveform-canvas {
  width: 100%;
  height: 80px;
  border-radius: 6px;
  background: rgba(26, 31, 46, 0.5);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.speed-indicators {
  display: flex;
  gap: 10px;
}

.speed-indicator {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  transition: all 0.3s ease;
}

.speed-indicator:hover {
  background: rgba(255, 255, 255, 0.08);
  transform: translateY(-1px);
}

.speed-indicator.upload .speed-icon {
  font-size: 16px;
  color: #1677ff;
}

.speed-indicator.download .speed-icon {
  font-size: 16px;
  color: #52c41a;
}

.speed-label {
  font-size: 9px;
  color: rgba(255, 255, 255, 0.5);
  font-weight: 600;
  letter-spacing: 0.5px;
  min-width: 30px;
}

.speed-value {
  font-size: 13px;
  font-weight: 700;
  color: #fff;
  margin-left: auto;
}

.transfer-details {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.transfer-speed-info {
  display: flex;
  gap: 10px;
}

.speed-badge {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 10px;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  transition: all 0.3s ease;
}

.speed-badge:hover {
  background: rgba(255, 255, 255, 0.08);
  transform: translateY(-1px);
}

.speed-badge.upload .badge-icon {
  font-size: 18px;
  color: #1677ff;
}

.speed-badge.download .badge-icon {
  font-size: 18px;
  color: #52c41a;
}

.badge-content {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.badge-label {
  font-size: 9px;
  color: rgba(255, 255, 255, 0.5);
  font-weight: 600;
  letter-spacing: 0.5px;
}

.badge-value {
  font-size: 14px;
  font-weight: 700;
  color: #fff;
  line-height: 1;
}

.transfer-progress {
  margin: 4px 0;
}

.transfer-progress :deep(.ant-progress-bg) {
  border-radius: 3px;
  box-shadow: 0 2px 8px rgba(22, 119, 255, 0.3);
}

.transfer-progress :deep(.ant-progress-text) {
  color: rgba(255, 255, 255, 0.85);
  font-size: 11px;
  font-weight: 600;
}

.transfer-eta {
  font-size: 10px;
  color: rgba(255, 255, 255, 0.6);
  text-align: center;
  font-weight: 500;
}

/* 右侧：计数区 */
.counter-section {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding-left: 20px;
  min-width: 220px;
}

.counter-row {
  display: flex;
  gap: 12px;
}

.counter-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  flex: 1;
  padding: 6px 10px;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.counter-icon {
  font-size: 24px;
}

.upload-icon {
  color: #1677ff;
}

.download-icon {
  color: #52c41a;
}

.counter-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.counter-label {
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.5px;
  color: rgba(255, 255, 255, 0.5);
}

.counter-value {
  font-size: 20px;
  font-weight: 700;
  color: #fff;
  line-height: 1;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .status-center {
    flex-direction: column;
    gap: 16px;
  }

  .connection-section,
  .transfer-section {
    border-right: none;
    border-bottom: 1px solid rgba(237, 242, 247, 0.1);
    padding-right: 0;
    padding-bottom: 12px;
  }

  .connection-section::after,
  .transfer-section::after {
    display: none;
  }

  .counter-section {
    padding-left: 0;
    justify-content: space-around;
  }
}

@media (max-width: 768px) {
  .status-center {
    padding: 10px 12px;
  }

  .counter-section {
    padding-left: 0;
  }

  .counter-row {
    flex-direction: column;
    gap: 8px;
  }

  .content-card {
    height: auto;
    min-height: 300px;
  }

  .activity-list {
    height: 250px;
  }
}

/* 三栏内容区域 */
.content-section {
  margin-top: 0;
}

.content-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.03), 0 1px 6px -1px rgba(0, 0, 0, 0.02),
    0 2px 4px 0 rgba(0, 0, 0, 0.02);
  border: 1px solid #edf2f7;
  display: flex;
  flex-direction: column;
  transition: all 0.3s ease;
  height: 380px;
}

.content-card:hover {
  border-color: #e2e8f0;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
}

.content-card :deep(.ant-card-body) {
  padding: 16px;
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.content-card :deep(.ant-card-head) {
  padding: 12px 16px;
  border-bottom: 1px solid #edf2f7;
  background: linear-gradient(to bottom, #fafbfc 0%, #ffffff 100%);
  flex-shrink: 0;
}

.content-card :deep(.ant-card-head-title) {
  font-size: 14px;
  font-weight: 600;
  color: rgba(0, 0, 0, 0.88);
}

/* 最近动态样式 */
.activity-card {
  height: 380px;
}

.activity-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  height: 100%;
  overflow-y: auto;
}

.activity-item {
  display: flex;
  gap: 12px;
  padding: 8px;
  border-radius: 4px;
  background: #fafbfc;
  border: 1px solid #edf2f7;
  transition: all 0.3s ease;
  animation: slideIn 0.3s ease;
}

.activity-item:hover {
  background: #f3f4f6;
  border-color: #e2e8f0;
  transform: translateX(2px);
}

.activity-time {
  color: rgba(0, 0, 0, 0.45);
  font-size: 12px;
  min-width: 40px;
  flex-shrink: 0;
}

.activity-text {
  color: rgba(0, 0, 0, 0.75);
  font-size: 13px;
  line-height: 1.5;
}

.empty-state {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 200px;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateX(-10px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

/* 滚动条样式优化 */
.activity-list::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

.activity-list::-webkit-scrollbar-track {
  background: #f8fafc;
  border-radius: 3px;
}

.activity-list::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 3px;
  transition: background 0.3s ease;
}

.activity-list::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}

/* 响应式适配 */
@media (max-width: 1200px) {
  .content-card {
    height: auto;
    min-height: 400px;
  }

  .activity-card {
    height: auto;
    min-height: 400px;
  }
}

@media (max-width: 768px) {
  .status-center {
    padding: 10px 12px;
  }

  .counter-section {
    padding-left: 0;
  }

  .counter-row {
    flex-direction: column;
    gap: 8px;
  }

  .content-card {
    height: auto;
    min-height: 300px;
  }

  .activity-card {
    height: auto;
    min-height: 300px;
  }

  .activity-list {
    height: 250px;
  }
}
</style>
