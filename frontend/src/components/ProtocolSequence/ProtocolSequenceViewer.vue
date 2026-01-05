<template>
  <div class="protocol-sequence-viewer" ref="containerRef">
    <!-- 空状态 -->
    <a-empty v-if="displayEvents.length === 0"
             description="等待协议交互数据..."
             :image="'https://gw.alipayobjects.com/zos/antfincdn/ZHrcdLPrvN/empty.svg'" />

    <!-- ECharts 2D 泳道时序图 -->
    <div v-else class="sequence-container">
      <v-chart :option="chartOption" autoresize class="chart" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick, onMounted, onUnmounted } from 'vue'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { ScatterChart, LinesChart, CustomChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  GridComponent,
  MarkLineComponent,
  GraphicComponent
} from 'echarts/components'
import { parseProtocolEvent } from './protocolParser'

use([
  CanvasRenderer,
  ScatterChart,
  LinesChart,
  CustomChart,
  TitleComponent,
  TooltipComponent,
  GridComponent,
  MarkLineComponent,
  GraphicComponent
])

const props = defineProps({
  events: {
    type: Array,
    default: () => []
  },
  clientIp: String,
  serverIp: String,
  serverPort: {
    type: Number,
    default: 21
  }
})

// 常量配置
const MAX_DISPLAY_COUNT = 50
const MIN_Y_INTERVAL = 50 // 最小纵向间距

// 容器引用
const containerRef = ref(null)

// FTP 协议 RFC 解释字典
const RFC_DESCRIPTIONS = {
  'USER': 'RFC 959: 用户名认证 - 指定登录用户身份',
  'PASS': 'RFC 959: 密码认证 - 提供用户密码进行身份验证',
  'PWD': 'RFC 959: 打印工作目录 - 返回当前工作目录路径',
  'CWD': 'RFC 959: 更改工作目录 - 切换到指定目录',
  'LIST': 'RFC 959: 列出文件 - 获取目录中的文件列表（详细格式）',
  'NLST': 'RFC 959: 名称列表 - 获取目录中的文件名列表（简单格式）',
  'RETR': 'RFC 959: 检索文件 - 从服务器下载文件',
  'STOR': 'RFC 959: 存储文件 - 上传文件到服务器',
  'DELE': 'RFC 959: 删除文件 - 删除服务器上的文件',
  'MKD': 'RFC 959: 创建目录 - 在服务器上创建新目录',
  'RMD': 'RFC 959: 删除目录 - 删除服务器上的目录',
  'TYPE': 'RFC 959: 传输类型 - 设置文件传输类型（ASCII/Binary）',
  'MODE': 'RFC 959: 传输模式 - 设置传输模式（Stream/Block/Compressed）',
  'PASV': 'RFC 959: 被动模式 - 进入被动传输模式',
  'PORT': 'RFC 959: 主动模式 - 指定客户端数据端口',
  'QUIT': 'RFC 959: 退出 - 断开FTP连接',
  'SYST': 'RFC 959: 系统类型 - 查询服务器操作系统类型',
  'FEAT': 'RFC 2389: 特性列表 - 查询服务器支持的扩展功能',
  'SIZE': 'RFC 3659: 文件大小 - 获取文件字节大小',
  'REST': 'RFC 3659: 断点续传 - 设置文件传输起始偏移量',
  'EPSV': 'RFC 2428: 扩展被动模式 - 支持IPv6的被动模式',
  'EPRT': 'RFC 2428: 扩展主动模式 - 支持IPv6的主动模式'
}

// 响应代码状态映射
const getResponseStatus = (code) => {
  if (!code) return 'info'
  const numCode = parseInt(code)
  if (numCode >= 200 && numCode < 300) return 'success'  // 2xx 成功
  if (numCode >= 300 && numCode < 400) return 'info'     // 3xx 需要进一步操作
  if (numCode >= 400 && numCode < 500) return 'warning'  // 4xx 客户端错误
  if (numCode >= 500) return 'error'                      // 5xx 服务器错误
  return 'info'
}

// 获取状态颜色
const getStatusColor = (status) => {
  switch (status) {
    case 'success': return '#52c41a'
    case 'error': return '#ff4d4f'
    case 'warning': return '#faad14'
    default: return '#1677ff'
  }
}

// 显示的事件（限制最新 50 条）
const displayEvents = computed(() => {
  const parsed = props.events
    .map(parseProtocolEvent)
    .filter(e => e !== null)

  return parsed.slice(-MAX_DISPLAY_COUNT)
})

// 标签
const clientLabel = computed(() => props.clientIp ? `Client\n${props.clientIp}` : 'Client')
const serverLabel = computed(() => {
  const host = props.serverIp || 'Server'
  return `Server\n${host}:${props.serverPort}`
})

// 构建 ECharts 配置
const chartOption = computed(() => {
  const events = displayEvents.value
  if (events.length === 0) return {}

  // 泳道位置：Client 在左 (x=0)，Server 在右 (x=1)
  const clientX = 0
  const serverX = 1

  // 计算动态高度
  const gridHeight = events.length * MIN_Y_INTERVAL
  const containerHeight = Math.max(400, gridHeight + 100)

  // 准备数据
  const lines = []      // 连接线数据
  const scatterData = [] // 散点数据（用于状态指示灯）

  events.forEach((event, index) => {
    const y = index * MIN_Y_INTERVAL  // Y 轴表示时间（越大越新），每条指令间隔50px
    const isLatest = index === events.length - 1 // 是否是最新一条

    if (event.direction === 'send') {
      // Client -> Server 命令
      const lineOpacity = isLatest ? 1 : 0.15 // 最新的完全不透明，历史的非常淡
      const lineWidth = isLatest ? 2 : 1.5

      lines.push({
        coords: [[clientX, y], [serverX, y]],
        lineStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 1, y2: 0,
            colorStops: [
              { offset: 0, color: 'rgba(22, 119, 255, ' + lineOpacity + ')' },
              { offset: 1, color: 'rgba(82, 196, 26, ' + lineOpacity + ')' }
            ]
          },
          width: lineWidth,
          type: 'solid',
          opacity: lineOpacity,
          curveness: 0.2, // 平滑微弧
          shadowBlur: isLatest ? 8 : 0,
          shadowColor: isLatest ? 'rgba(22, 119, 255, 0.5)' : 'transparent'
        },
        effect: {
          show: isLatest,
          period: 3,
          trailLength: 0.1,
          symbol: 'circle',
          symbolSize: 4,
          color: '#1677ff',
          loop: true
        },
        protocol: event.protocol,
        content: event.content,
        timestamp: event.timestamp,
        type: 'command',
        isLatest: isLatest,
        label: {
          show: true,
          position: 'top',
          distance: 12,
          offset: [20, -12], // 左上偏移
          align: 'left',
          formatter: event.protocol,
          fontSize: 11,
          fontWeight: isLatest ? 600 : 400,
          color: isLatest ? '#1677ff' : 'rgba(22, 119, 255, 0.5)',
          backgroundColor: 'rgba(255, 255, 255, 0.9)',
          padding: [4, 8],
          borderRadius: 4,
          borderWidth: isLatest ? 1 : 0,
          borderColor: 'rgba(22, 119, 255, 0.3)'
        }
      })

    } else if (event.direction === 'recv') {
      // Server -> Client 响应
      const status = getResponseStatus(event.responseCode)
      const statusColor = getStatusColor(status)
      const isSuccess = status === 'success'
      const isError = status === 'error'
      const lineOpacity = isLatest ? 1 : 0.15
      const lineWidth = isLatest ? 2 : 1.5

      lines.push({
        coords: [[serverX, y], [clientX, y]],
        lineStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 1, y2: 0,
            colorStops: [
              { offset: 0, color: statusColor.replace(')', ', ' + lineOpacity + ')').replace('rgb', 'rgba') },
              { offset: 1, color: statusColor.replace(')', ', ' + (lineOpacity * 0.6) + ')').replace('rgb', 'rgba') }
            ]
          },
          width: lineWidth,
          type: 'solid',
          opacity: lineOpacity,
          curveness: 0.2, // 平滑微弧
          shadowBlur: isLatest ? (isError ? 12 : 10) : 0,
          shadowColor: isLatest ? (isSuccess ? 'rgba(82, 196, 26, 0.6)' : (isError ? 'rgba(255, 77, 79, 0.7)' : 'rgba(250, 173, 20, 0.5)')) : 'transparent'
        },
        effect: {
          show: isLatest,
          period: isError ? 1.5 : 3,  // 错误时闪烁更快
          trailLength: 0.1,
          symbol: 'circle',
          symbolSize: isError ? 6 : 4,
          color: statusColor,
          loop: true
        },
        responseCode: event.responseCode,
        content: event.content,
        status: status,
        type: 'response',
        isLatest: isLatest,
        label: {
          show: true,
          position: 'bottom',
          distance: 12,
          offset: [-20, 12], // 右下偏移
          align: 'right',
          formatter: event.responseCode,
          fontSize: 11,
          fontWeight: isLatest ? 600 : 400,
          color: isLatest ? statusColor : statusColor.replace(')', ', 0.5)').replace('rgb', 'rgba'),
          backgroundColor: 'rgba(255, 255, 255, 0.9)',
          padding: [4, 8],
          borderRadius: 4,
          borderWidth: isLatest ? 1 : 0,
          borderColor: statusColor.replace(')', ', 0.3)').replace('rgb', 'rgba')
        }
      })

      // 添加状态指示灯（散点）- 只为最新的显示
      if (isLatest) {
        scatterData.push({
          value: [serverX, y, event.responseCode],
          itemStyle: {
            color: statusColor,
            shadowBlur: isSuccess ? 15 : (isError ? 20 : 10),
            shadowColor: isSuccess ? 'rgba(82, 196, 26, 0.8)' : (isError ? 'rgba(255, 77, 79, 0.9)' : 'rgba(250, 173, 20, 0.6)')
          },
          status: status,
          responseCode: event.responseCode,
          content: event.content
        })
      }
    }
  })

  return {
    backgroundColor: 'rgba(250, 251, 252, 0.95)',
    grid: {
      left: '15%',
      right: '15%',
      top: '8%',
      bottom: '5%',
      height: gridHeight,
      containLabel: true
    },
    xAxis: {
      type: 'value',
      min: -0.1,
      max: 1.1,
      show: false
    },
    yAxis: {
      type: 'value',
      min: -MIN_Y_INTERVAL / 2,
      max: events.length * MIN_Y_INTERVAL - MIN_Y_INTERVAL / 2,
      inverse: false,  // 从下往上（时间轴向上）
      show: false
    },
    series: [
      // 激光线条（带特效和标签）
      {
        type: 'lines',
        coordinateSystem: 'cartesian2d',
        zlevel: 1,
        effect: {
          show: true,
          period: 3,
          trailLength: 0.1,
          symbolSize: 4
        },
        lineStyle: {
          curveness: 0.2  // 贝塞尔曲线弧度
        },
        data: lines,
        emphasis: {
          lineStyle: {
            width: 3,
            shadowBlur: 15,
            opacity: 1
          },
          label: {
            show: true
          }
        }
      },
      // 状态指示灯（散点 - 呼吸灯效果）
      {
        type: 'scatter',
        coordinateSystem: 'cartesian2d',
        zlevel: 2,
        symbolSize: 8,
        data: scatterData,
        animation: true,
        animationDuration: 1000,
        animationEasing: 'cubicOut',
        emphasis: {
          scale: 1.5,
          itemStyle: {
            shadowBlur: 25
          }
        }
      },
      // Client 泳道标记
      {
        type: 'scatter',
        coordinateSystem: 'cartesian2d',
        zlevel: 0,
        symbolSize: 0,
        label: {
          show: true,
          position: 'left',
          formatter: clientLabel.value,
          fontSize: 12,
          fontWeight: 600,
          color: 'rgba(0, 0, 0, 0.88)',
          backgroundColor: 'rgba(255, 255, 255, 0.95)',
          padding: [6, 10],
          borderRadius: 6,
          borderWidth: 1,
          borderColor: '#d9d9f0'
        },
        data: [[clientX, events.length * MIN_Y_INTERVAL - MIN_Y_INTERVAL / 2]]
      },
      // Server 泳道标记
      {
        type: 'scatter',
        coordinateSystem: 'cartesian2d',
        zlevel: 0,
        symbolSize: 0,
        label: {
          show: true,
          position: 'right',
          formatter: serverLabel.value,
          fontSize: 12,
          fontWeight: 600,
          color: 'rgba(0, 0, 0, 0.88)',
          backgroundColor: 'rgba(255, 255, 255, 0.95)',
          padding: [6, 10],
          borderRadius: 6,
          borderWidth: 1,
          borderColor: '#d9d9f0'
        },
        data: [[serverX, events.length * MIN_Y_INTERVAL - MIN_Y_INTERVAL / 2]]
      }
    ],
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255, 255, 255, 0.98)',
      borderColor: '#e8e8e8',
      borderWidth: 1,
      textStyle: {
        color: 'rgba(0, 0, 0, 0.88)',
        fontSize: 12
      },
      padding: [12, 16],
      formatter: function(params) {
        const data = params.data

        if (params.seriesType === 'lines') {
          // 线条：显示协议详细信息
          if (data.type === 'command') {
            const rfcDesc = RFC_DESCRIPTIONS[data.protocol] || '未知协议'
            return `
              <div style="padding: 4px 0;">
                <div style="font-weight: 600; color: #1677ff; margin-bottom: 8px;">
                  <span style="font-size: 14px;">${data.protocol}</span>
                  ${data.isLatest ? '<span style="margin-left: 8px; font-size: 11px; color: #52c41a;">● 最新</span>' : ''}
                </div>
                <div style="color: rgba(0, 0, 0, 0.65); margin-bottom: 6px; font-size: 11px; line-height: 1.5;">
                  ${rfcDesc}
                </div>
                <div style="color: rgba(0, 0, 0, 0.75); font-family: 'Courier New', monospace; font-size: 11px;">
                  ${data.content || ''}
                </div>
                <div style="color: rgba(0, 0, 0, 0.45); margin-top: 6px; font-size: 10px;">
                  ${data.timestamp || ''}
                </div>
              </div>
            `
          } else if (data.type === 'response') {
            const statusText = data.status === 'success' ? '✓ 成功' : (data.status === 'error' ? '✗ 错误' : '⚠ 警告')
            const statusColor = getStatusColor(data.status)
            return `
              <div style="padding: 4px 0;">
                <div style="font-weight: 600; color: ${statusColor}; margin-bottom: 8px;">
                  <span style="font-size: 14px; background: ${statusColor}15; padding: 2px 8px; border-radius: 4px;">${data.responseCode}</span>
                  <span style="margin-left: 8px; font-size: 12px;">${statusText}</span>
                  ${data.isLatest ? '<span style="margin-left: 8px; font-size: 11px; color: #52c41a;">● 最新</span>' : ''}
                </div>
                <div style="color: rgba(0, 0, 0, 0.75); font-family: 'Courier New', monospace; font-size: 11px;">
                  ${data.content || ''}
                </div>
              </div>
            `
          }
        } else if (params.seriesType === 'scatter' && data.status) {
          // 散点：显示状态指示灯信息
          const statusText = data.status === 'success' ? '✓ 成功响应' : (data.status === 'error' ? '✗ 错误响应' : '⚠ 警告响应')
          const statusColor = getStatusColor(data.status)
          return `
            <div style="padding: 4px 0;">
              <div style="font-weight: 600; color: ${statusColor}; font-size: 13px;">
                ${statusText}
              </div>
              <div style="color: rgba(0, 0, 0, 0.75); margin-top: 6px; font-size: 11px;">
                代码: <span style="background: ${statusColor}15; padding: 2px 6px; border-radius: 3px; font-family: monospace;">${data.responseCode}</span>
              </div>
            </div>
          `
        }

        return ''
      }
    }
  }
})
</script>

<style scoped>
.protocol-sequence-viewer {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.sequence-container {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  background: linear-gradient(135deg, rgba(250, 251, 252, 0.95) 0%, rgba(248, 250, 252, 0.98) 100%);
  border-radius: 8px;
}

.chart {
  width: 100%;
  height: auto;
  min-height: 400px;
}

/* 滚动条样式 */
.sequence-container::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

.sequence-container::-webkit-scrollbar-track {
  background: #f8fafc;
  border-radius: 3px;
}

.sequence-container::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 3px;
  transition: background 0.3s ease;
}

.sequence-container::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}
</style>
