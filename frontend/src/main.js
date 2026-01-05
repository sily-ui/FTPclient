import { createApp } from 'vue'
import { createPinia } from 'pinia'
import Antd from 'ant-design-vue'
import 'ant-design-vue/dist/reset.css'
import App from './App.vue'
import router from './router'
import { useTransferStore } from './store/transfer'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)
app.use(Antd)

// 初始化 transfer store 并从 localStorage 加载持久化的队列
const transferStore = useTransferStore()
transferStore.loadQueueFromStorage()
console.log('[App] 应用初始化完成，已从 localStorage 加载传输队列')

// 全局样式
const style = document.createElement('style')
style.textContent = `
  html, body {
    background-color: #f5f5f5;
    font-size: 16px;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
  }
  
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
      'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
      sans-serif;
  }
  
  .ant-menu {
    font-size: 16px;
  }
  
  .ant-btn {
    font-size: 16px;
  }
  
  p, div, span {
    font-size: 16px;
  }
  
  .ant-card {
    box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.03), 0 1px 6px -1px rgba(0, 0, 0, 0.02),
      0 2px 4px 0 rgba(0, 0, 0, 0.02);
  }
`
document.head.appendChild(style)

app.mount('#app')
