<template>
  <a-card
    title="协议运行深度监控"
    :bordered="false"
    class="protocol-monitoring-card"
  >
    <a-row :gutter="16">
      <!-- 左侧：雷达图 - "响应延迟分析" -->
      <a-col :span="12">
        <div class="chart-section">
          <h3 class="chart-title">响应延迟分析</h3>
          <div class="chart-wrapper">
            <v-chart :option="radarOption" autoresize />
          </div>
        </div>
      </a-col>

      <!-- 右侧：玫瑰图 - "会话负载统计" -->
      <a-col :span="12">
        <div class="chart-section">
          <h3 class="chart-title">会话负载统计</h3>
          <div class="chart-wrapper">
            <v-chart :option="roseOption" autoresize />
          </div>
        </div>
      </a-col>
    </a-row>
  </a-card>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import { useConnectionStore } from '../store/connection'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { BarChart, PieChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  PolarComponent
} from 'echarts/components'

use([
  CanvasRenderer,
  BarChart,
  PieChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  PolarComponent
])

const connectionStore = useConnectionStore()

// 极坐标柱状图数据 - 响应延迟分析
const polarBarData = ref({
  categories: ['请求1', '请求2', '请求3', '请求4', '请求5', '请求6', '请求7', '请求8', '请求9', '请求10'],
  controlConnection: [],
  dataConnection: []
})

// 玫瑰图数据
const roseData = ref([
  { name: 'RETR/STOR (传输)', value: 10 },
  { name: 'LIST/NLST (浏览)', value: 5 },
  { name: 'CWD/PWD (路径)', value: 8 },
  { name: 'USER/PASS (鉴权)', value: 3 }
])

// 极坐标堆叠柱状图配置 - 雷达扫描仪效果
const radarOption = computed(() => ({
  tooltip: {
    trigger: 'axis',
    axisPointer: {
      type: 'shadow'
    }
  },
  legend: {
    bottom: 5,
    data: ['控制连接', '数据连接']
  },
  polar: {
    radius: '65%'
  },
  angleAxis: {
    type: 'category',
    data: polarBarData.value.categories,
    startAngle: 90,
    splitLine: {
      show: true,
      lineStyle: {
        color: 'rgba(0, 0, 0, 0.06)',
        type: 'dashed'
      }
    },
    axisLine: {
      show: false
    }
  },
  radiusAxis: {
    min: 0,
    max: 100,
    axisLabel: {
      show: false
    },
    axisLine: {
      show: false
    },
    splitLine: {
      lineStyle: {
        color: 'rgba(0, 0, 0, 0.06)'
      }
    }
  },
  series: [
    {
      type: 'bar',
      name: '控制连接',
      data: polarBarData.value.controlConnection,
      coordinateSystem: 'polar',
      stack: 'latency',
      itemStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(22, 119, 255, 0.9)' },
            { offset: 1, color: 'rgba(22, 119, 255, 0.4)' }
          ]
        }
      },
      emphasis: {
        focus: 'series'
      },
      animationDuration: 800,
      animationDurationUpdate: 500
    },
    {
      type: 'bar',
      name: '数据连接',
      data: polarBarData.value.dataConnection,
      coordinateSystem: 'polar',
      stack: 'latency',
      itemStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(6, 182, 212, 0.9)' },
            { offset: 1, color: 'rgba(6, 182, 212, 0.4)' }
          ]
        }
      },
      emphasis: {
        focus: 'series'
      },
      animationDuration: 800,
      animationDurationUpdate: 500
    }
  ]
}))

// 玫瑰图配置
const roseOption = computed(() => ({
  tooltip: {
    trigger: 'item',
    formatter: '{b}: {c} ({d}%)'
  },
  legend: {
    bottom: 5,
    left: 'center'
  },
  series: [{
    type: 'pie',
    radius: ['30%', '70%'],
    roseType: 'area',
    itemStyle: {
      borderRadius: 5
    },
    data: roseData.value,
    color: ['#1677ff', '#9333ea', '#14b8a6', '#8b5cf6']
  }]
}))

// 初始化数据
const initializeData = () => {
  // 初始化极坐标柱状图数据
  polarBarData.value.controlConnection = []
  polarBarData.value.dataConnection = []

  for (let i = 0; i < 10; i++) {
    polarBarData.value.controlConnection.push(Math.floor(Math.random() * 30) + 20) // 20-50ms
    polarBarData.value.dataConnection.push(Math.floor(Math.random() * 50) + 30) // 30-80ms
  }

  // 初始化玫瑰图数据
  roseData.value[0].value = Math.floor(Math.random() * 50) + 10
  roseData.value[1].value = Math.floor(Math.random() * 30) + 5
  roseData.value[2].value = Math.floor(Math.random() * 20) + 5
  roseData.value[3].value = Math.floor(Math.random() * 10) + 2
}

// 更新数据 - 模拟雷达扫描动态效果
const updateData = () => {
  // 更新极坐标柱状图数据（循环更新，产生旋转增长效果）
  polarBarData.value.controlConnection = polarBarData.value.controlConnection.map(() =>
    Math.floor(Math.random() * 30) + 20
  )
  polarBarData.value.dataConnection = polarBarData.value.dataConnection.map(() =>
    Math.floor(Math.random() * 50) + 30
  )

  // 玫瑰图数据随机增长
  if (Math.random() > 0.8) {
    const randomIndex = Math.floor(Math.random() * 4)
    roseData.value[randomIndex].value += Math.floor(Math.random() * 3) + 1
  }
}

let updateInterval = null

onMounted(() => {
  initializeData()

  if (connectionStore.connected) {
    updateInterval = setInterval(updateData, 3000)
  }
})

watch(() => connectionStore.connected, (isConnected) => {
  if (isConnected && !updateInterval) {
    updateInterval = setInterval(updateData, 3000)
  } else if (!isConnected && updateInterval) {
    clearInterval(updateInterval)
    updateInterval = null
  }
})

onBeforeUnmount(() => {
  if (updateInterval) {
    clearInterval(updateInterval)
  }
})
</script>

<style scoped>
.protocol-monitoring-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.03), 0 1px 6px -1px rgba(0, 0, 0, 0.02),
    0 2px 4px 0 rgba(0, 0, 0, 0.02);
  border: 1px solid #edf2f7;
  transition: all 0.3s ease;
  height: 380px;
  display: flex;
  flex-direction: column;
}

.protocol-monitoring-card:hover {
  border-color: #e2e8f0;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
}

.protocol-monitoring-card :deep(.ant-card-head) {
  padding: 12px 16px;
  border-bottom: 1px solid #edf2f7;
  background: linear-gradient(to bottom, #fafbfc 0%, #ffffff 100%);
  flex-shrink: 0;
}

.protocol-monitoring-card :deep(.ant-card-head-title) {
  font-size: 14px;
  font-weight: 600;
  color: rgba(0, 0, 0, 0.88);
}

.protocol-monitoring-card :deep(.ant-card-body) {
  padding: 16px;
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.protocol-monitoring-card :deep(.ant-row) {
  height: 100%;
}

.chart-section {
  display: flex;
  flex-direction: column;
  gap: 8px;
  height: 100%;
}

.chart-title {
  font-size: 13px;
  font-weight: 600;
  color: rgba(0, 0, 0, 0.75);
  margin: 0 0 4px 0;
  padding: 0;
}

.chart-wrapper {
  flex: 1;
  width: 100%;
  min-height: 0;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .protocol-monitoring-card {
    height: auto;
    min-height: 400px;
  }
}

@media (max-width: 768px) {
  .protocol-monitoring-card {
    height: auto;
    min-height: 300px;
  }
}
</style>
