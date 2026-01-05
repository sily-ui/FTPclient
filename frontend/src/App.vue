<template>
  <a-layout style="min-height: 100vh">
    <!-- 顶部导航栏 -->
    <a-layout-header class="app-header">
      <div class="app-logo">
        <img src="/FTP.svg" alt="FTP Logo" class="logo-icon" />
        <h1>FTP客户端的设计与实现</h1>
      </div>
    </a-layout-header>

    <!-- 主内容区域 -->
    <a-layout>
      <!-- 侧边栏 -->
      <a-layout-sider v-model:collapsed="collapsed" :trigger="null" collapsible class="app-sider">
        <a-menu
          v-model:selectedKeys="siderSelectedKeys"
          mode="inline"
          :items="siderMenuItems"
          @click="handleSiderMenuClick"
        />
      </a-layout-sider>

      <!-- 内容区域 -->
      <a-layout>
        <a-layout-content class="app-content">
          <router-view />
        </a-layout-content>
      </a-layout>
    </a-layout>
  </a-layout>
</template>

<script setup>
import { ref, computed, h } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import {
  HomeOutlined,
  LinkOutlined,
  FileOutlined,
} from '@ant-design/icons-vue'

const router = useRouter()
const route = useRoute()
const collapsed = ref(false)

// 根据当前路由计算选中的菜单
const siderSelectedKeys = computed(() => {
  if (route.path === '/home') {
    return ['0']
  } else if (route.path === '/connect') {
    return ['1']
  } else if (route.path === '/files') {
    return ['2']
  } else {
    // 默认显示主页
    return ['0']
  }
})

const siderMenuItems = [
  {
    key: '0',
    icon: () => h(HomeOutlined),
    label: '主页',
  },
  {
    key: '1',
    icon: () => h(LinkOutlined),
    label: '连接服务器',
  },
  {
    key: '2',
    icon: () => h(FileOutlined),
    label: '文件管理',
  },
]

const handleSiderMenuClick = (e) => {
  if (e.key === '0') {
    router.push('/home')
  } else if (e.key === '1') {
    router.push('/connect')
  } else if (e.key === '2') {
    router.push('/files')
  }
}
</script>

<style scoped>
.app-header {
  background: #f0f2f5;
  color: rgba(0, 0, 0, 0.88);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.03);
  border-bottom: 1px solid #e8e8e8;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  height: 64px;
}

.app-logo {
  display: flex;
  align-items: center;
  gap: 16px;
}

.logo-icon {
  width: 40px;
  height: 40px;
  object-fit: contain;
}

.app-logo h1 {
  color: rgba(0, 0, 0, 0.88);
  margin: 0;
  font-size: 28px;
  font-weight: 600;
}

.app-sider {
  background: #ffffff;
  position: fixed;
  left: 0;
  top: 64px;
  bottom: 0;
  overflow-y: auto;
  z-index: 10;
  width: 200px;
}

.app-sider :deep(.ant-menu) {
  background: transparent;
  border-right: 1px solid #e8e8e8;
}

.app-content {
  margin-left: 200px;
  margin-top: 64px;
  padding: 0;
  background: #fafafa;
  min-height: calc(100vh - 64px);
  overflow-y: auto;
}
</style>
