<template>
  <div class="index-container">
    <h1 style="padding: 20px;">FTP客户端 - 测试页面</h1>

    <!-- 简单的状态显示 -->
    <div style="padding: 20px;">
      <div class="test-card">
        <h2>系统状态测试</h2>
        <p>✓ 页面已成功渲染</p>
        <p>✓ Vue 组件正常工作</p>
        <p>连接状态: {{ connectionStatus ? '✓ 已连接' : '✗ 未连接' }}</p>
      </div>

      <div class="test-card">
        <h2>Store 测试</h2>
        <p>Connection Store: {{ connectionStore ? '✓ 加载成功' : '✗ 加载失败' }}</p>
        <p>Transfer Store: {{ transferStore ? '✓ 加载成功' : '✗ 加载失败' }}</p>
      </div>

      <div class="test-card">
        <h2>统计数据</h2>
        <p>上传次数: {{ uploadCount }}</p>
        <p>下载次数: {{ downloadCount }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useConnectionStore } from '../../store/connection'
import { useTransferStore } from '../../store/transfer'

const connectionStore = useConnectionStore()
const transferStore = useTransferStore()

const connectionStatus = computed(() => connectionStore?.connected || false)
const uploadCount = computed(() => transferStore?.uploadCount || 0)
const downloadCount = computed(() => transferStore?.downloadCount || 0)
</script>

<style scoped>
.index-container {
  padding: 24px;
  background: #f8fafc;
  min-height: 100vh;
}

.test-card {
  background: white;
  padding: 24px;
  border-radius: 8px;
  margin-bottom: 16px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.test-card h2 {
  margin: 0 0 16px 0;
  color: #1677ff;
}

.test-card p {
  margin: 8px 0;
  font-size: 14px;
  color: #666;
}
</style>
