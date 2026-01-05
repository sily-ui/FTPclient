<template>
  <div class="connect-container">
    <a-row :gutter="[24, 24]" class="equal-height-row">
      <a-col :xs="24" :sm="24" :md="12" :lg="12">
        <a-card title="连接FTP服务器">
          <a-form
            :model="formData"
            :label-col="{ span: 6 }"
            :wrapper-col="{ span: 18 }"
            @finish="onFinish"
            @finishFailed="onFinishFailed"
          >
            <a-form-item
              label="服务器地址"
              name="host"
              :rules="[{ required: true, message: '请输入服务器地址' }]"
            >
              <a-input
                v-model:value="formData.host"
                placeholder="例如: ftp.example.com"
              />
            </a-form-item>

            <a-form-item
              label="端口"
              name="port"
              :rules="[{ required: true, message: '请输入端口号' }]"
            >
              <a-input-number
                v-model:value="formData.port"
                placeholder="默认: 21"
                :min="1"
                :max="65535"
                style="width: 100%"
              />
            </a-form-item>

            <a-form-item
              label="用户名"
              name="username"
              :rules="[{ required: true, message: '请输入用户名' }]"
            >
              <a-input
                v-model:value="formData.username"
                placeholder="请输入用户名"
              />
            </a-form-item>

            <a-form-item
              label="密码"
              name="password"
              :rules="[{ required: true, message: '请输入密码' }]"
            >
              <a-input-password
                v-model:value="formData.password"
                placeholder="请输入密码"
              />
            </a-form-item>

            <a-form-item
              label="传输模式"
              name="passive"
            >
              <a-radio-group v-model:value="formData.passive">
                <a-radio :value="true">
                  <span style="font-weight: 600;">被动模式 (PASV)</span>
                  <div style="font-size: 12px; color: rgba(0, 0, 0, 0.45); margin-top: 4px;">
                    推荐使用。客户端主动连接服务器，防火墙友好
                  </div>
                </a-radio>
                <a-radio :value="false" style="margin-top: 12px;">
                  <span style="font-weight: 600;">主动模式 (PORT)</span>
                  <div style="font-size: 12px; color: rgba(0, 0, 0, 0.45); margin-top: 4px;">
                    服务器主动连接客户端，防火墙可能会阻止连接
                  </div>
                </a-radio>
              </a-radio-group>
            </a-form-item>

            <a-form-item :wrapper-col="{ span: 24 }">
              <a-alert
                message="传输模式说明"
                type="info"
                show-icon
              >
                <template #description>
                  <div style="line-height: 1.8;">
                    <p style="margin: 0 0 8px 0;"><strong>被动模式 (PASV)</strong>：客户端向服务器发送 PASV 命令，服务器返回数据端口，客户端主动连接。所有连接都由客户端发起，可穿透防火墙。</p>
                    <p style="margin: 0;"><strong>主动模式 (PORT)</strong>：客户端向服务器发送 PORT 命令告知自己监听的端口，服务器主动连接客户端。若客户端防火墙阻止入站连接，连接将失败。</p>
                  </div>
                </template>
              </a-alert>
            </a-form-item>

            <a-form-item :wrapper-col="{ offset: 6, span: 18 }">
              <a-space>
                <a-button
                  type="primary"
                  html-type="submit"
                  :loading="connecting"
                  size="large"
                >
                  <template #icon><LoginOutlined /></template>
                  连接
                </a-button>
                <a-button size="large" @click="resetForm">
                  重置
                </a-button>
              </a-space>
            </a-form-item>
          </a-form>
        </a-card>
      </a-col>

      <a-col :xs="24" :sm="24" :md="12" :lg="12">
        <a-card title="快速测试">
          <p>点击下方按钮使用公开的FTP测试服务器进行测试：</p>

          <a-list
            :data-source="testServers"
            :bordered="false"
            :split="false"
          >
            <template #renderItem="{ item }">
              <a-list-item>
                <a-list-item-meta>
                  <template #title>{{ item.name }}</template>
                  <template #description>
                    <p>地址: {{ item.host }}:{{ item.port }}</p>
                    <p>用户: {{ item.username }}</p>
                  </template>
                </a-list-item-meta>
                <template #extra>
                  <a-button type="primary" @click="useTestServer(item)">
                    使用
                  </a-button>
                </template>
              </a-list-item>
            </template>
          </a-list>

          <a-divider />

          <a-alert
            message="连接状态"
            :description="`当前连接: ${connectionStatus}`"
            type="info"
            show-icon
          />
        </a-card>
      </a-col>
    </a-row>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { LoginOutlined } from '@ant-design/icons-vue'
import { useConnectionStore } from '../../store/connection'

const router = useRouter()
const connectionStore = useConnectionStore()

const formData = reactive({
  host: '',
  port: 21,
  username: '',
  password: '',
  passive: true
})

const connecting = ref(false)
const connectionStatus = ref('未连接')

const testServers = [
  {
    name: '公开测试服务器',
    host: 'test.rebex.net',
    port: 21,
    username: 'demo',
    password: 'password'
  },
  {
    name: '本地测试',
    host: 'localhost',
    port: 2121,
    username: 'testuser',
    password: 'testpass'
  }
]

const onFinish = async () => {
  connecting.value = true

  try {
    console.log('开始连接...')
    await connectionStore.connect(formData)
    console.log('\u8fde接成功！sessionId:', connectionStore.sessionId)
    message.success('连接成功！')
    connectionStatus.value = `已连接至 ${formData.host}:${formData.port}`

    // 立即跳转到文件管理页面
    setTimeout(() => {
      console.log('正在跳转到文件管理页面...')
      router.push('/files').catch(err => {
        console.error('路由跳转失败:', err)
        message.error(`路由跳转失败: ${err.message}`)
      })
    }, 500)
  } catch (error) {
    console.error('连接失败:', error)
    message.error(error.message || '连接失败')
    connectionStatus.value = '连接失败'
  } finally {
    connecting.value = false
  }
}

const onFinishFailed = (errorInfo) => {
  console.log('Failed:', errorInfo)
}

const resetForm = () => {
  formData.host = ''
  formData.port = 21
  formData.username = ''
  formData.password = ''
  formData.passive = true
}

const useTestServer = (server) => {
  formData.host = server.host
  formData.port = server.port
  formData.username = server.username
  formData.password = server.password
  formData.passive = true
  message.success('已填入测试服务器信息')
}
</script>

<style scoped>
.connect-container {
  padding: 0 24px 24px 24px;
}

.connect-container > .equal-height-row {
  margin-top: 20px;
}

/* 关键：实现左右卡片等高 */
.equal-height-row {
  display: flex;
  flex-wrap: wrap;
}
.equal-height-row :deep(.ant-col) {
  display: flex;
}
.equal-height-row :deep(.ant-card) {
  flex: 1;
  display: flex;
  flex-direction: column;
  width: 100%; /* 确保在移动端也能撑满 */
}

/* 提升整体字体大小 */
:deep(.ant-card-head-title) {
  font-size: 20px; /* 标题加大 */
  font-weight: 600;
  padding: 16px 0;
}

:deep(.ant-form-item-label > label) {
  font-size: 16px; /* 表单 Label 加大 */
  height: 40px;
}

/* 输入框高度和字体同步加大 */
:deep(.ant-input),
:deep(.ant-input-number-input),
:deep(.ant-input-password .ant-input) {
  font-size: 16px;
  height: 40px; 
  line-height: 40px;
}

/* 按钮基础样式 */
:deep(.ant-btn) {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 40px;
  padding: 0 24px;
  font-size: 16px;
  font-weight: 500;
  border-radius: 6px;
  white-space: nowrap;
  transition: all 0.3s ease;
}

/* 按钮悬停效果 */
:deep(.ant-btn:hover) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

/* 按钮图标间距 */
:deep(.ant-btn .anticon) {
  font-size: 18px;
}

/* 右侧列表和提示文本 */
:deep(.ant-list-item-meta-title) {
  font-size: 17px; /* 测试服务器名称加大 */
  margin-bottom: 8px;
}

:deep(.ant-list-item-meta-description p) {
  font-size: 14px;
  line-height: 1.8;
  color: rgba(0, 0, 0, 0.45);
}

:deep(.ant-alert-message) {
  font-size: 16px;
  font-weight: 500;
}

:deep(.ant-form-item) {
  margin-bottom: 28px;
}
</style>