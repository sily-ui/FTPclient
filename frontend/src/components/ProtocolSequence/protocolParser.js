/**
 * 协议事件解析器
 */

/**
 * 解析协议事件
 * @param {Object} event - WebSocket 接收的协议事件
 * @returns {Object} 结构化的时序事件
 */
export function parseProtocolEvent(event) {
  const { direction, content, code, timestamp } = event

  // 解析发送的命令：USER anonymous
  if (direction === 'send') {
    const parts = content.trim().split(/\s+/)
    const protocol = parts[0]
    const args = parts.slice(1).join(' ')

    return {
      id: `event-${timestamp}`,
      timestamp: new Date(timestamp * 1000).toLocaleTimeString(),
      type: 'command',
      direction: 'send',
      protocol: protocol,
      content: args,
      responseCode: null
    }
  }

  // 解析接收的响应：331 Password required
  if (direction === 'recv') {
    return {
      id: `event-${timestamp}`,
      timestamp: new Date(timestamp * 1000).toLocaleTimeString(),
      type: 'response',
      direction: 'recv',
      protocol: null,
      content: content.trim(),
      responseCode: code ? String(code) : null
    }
  }

  return null
}

/**
 * 检测数据通道状态
 * @param {Array} events - 时序事件列表
 * @returns {Array} 数据通道对象列表
 */
export function detectDataChannels(events) {
  const dataChannels = []
  let pasvIndex = -1
  let inDataChannel = false

  events.forEach((event, index) => {
    // 检测 PASV 命令
    if (event.protocol === 'PASV' && event.type === 'command') {
      pasvIndex = index
    }

    // 检测 227 响应（进入被动模式）
    if (event.responseCode === '227' && pasvIndex !== -1) {
      inDataChannel = true
      dataChannels.push({
        id: `channel-${pasvIndex}`,
        startIndex: pasvIndex,
        endIndex: null,
        state: 'established'
      })
      pasvIndex = -1
    }

    // 检测 226/250 响应（传输完成）
    if ((event.responseCode === '226' || event.responseCode === '250') && inDataChannel) {
      const lastChannel = dataChannels[dataChannels.length - 1]
      if (lastChannel && lastChannel.endIndex === null) {
        lastChannel.endIndex = index
        lastChannel.state = 'closed'
      }
      inDataChannel = false
    }
  })

  return dataChannels
}
