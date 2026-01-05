# FTP 传输助手
一个功能完整的 FTP 客户端应用，采用前后端分离架构，支持文件传输、断点续传、协议监控等功能。

<!-- 这是一张图片，ocr 内容为： -->
![](https://img.shields.io/badge/license-MIT-blue.svg)  
<!-- 这是一张图片，ocr 内容为： -->
![](https://img.shields.io/badge/python-3.8+-green.svg)  
<!-- 这是一张图片，ocr 内容为： -->
![](https://img.shields.io/badge/vue-3.3+-brightgreen.svg)

## 应用截图
### 主界面
主界面展示了连接状态、实时传输信息和数据统计，提供一目了然的系统概览。

<!-- 这是一张图片，ocr 内容为： -->
![](screenshots/home.png)<!-- 这是一张图片，ocr 内容为：FTP客户端的设计与实现 ETP 主页 FTP传输助手 连接服务器 专业的文件传输解决方案,支持断点续传和多线程加速 开始连接 口文件管理 断点续传 文件传输 高效传输 安全连接 连接状态 数量统计 SEMION TOTAT 0 B 实时质量石吐引学 未连接 下载次数 0 0 KB/S 最近动态 协议运行深度监控 会话负载统计 响应延迟分析 请求1 请求10 RETR/STOR( USER/PASS( 请求2 诗求9 暂无活动 请求3 请求8 请求4 请求7 CWD/PWD LIST/NLST ( RETR/STOR(传输) LIST/NLST (刘苑) CWD/PWD(路闭) 请求6 消求5 控制连接 数据连楼 USER/PASS(监权) -->
![](https://cdn.nlark.com/yuque/0/2026/png/42926946/1767612557774-11bb5a70-2141-428d-805e-b93ec7e21bff.png)

### 连接界面
简洁直观的连接配置界面，支持主动/被动模式切换。

<!-- 这是一张图片，ocr 内容为： -->
![](screenshots/connect.png)<!-- 这是一张图片，ocr 内容为：FTP客户端的设计与实现 主页 快速测试 连接FTP服务器 连接服务器 口文件管理 点击下方按纽使用公开的FTP测试服务器进行测试: 服务器地址: 例如:FTP.EXAMPLE.COM 公开测试服务器 21 出口: 地址: TEST.REBEX.NET:21 使用 用户:DEMO 用户名: 请输入用户名 本地测试 地址:LOXALHOST 2121 密码: 请输入密码 使用 用户:TESTUSER 被动模式(PASV) 传输模式: 推荐使用,客户破主动连接服务器,防火墙友好 主动模式(PORT) 连接状态 服务器主动连接客户端,防火墙可能会阻止连接 当前连接:未连接 传输模式说明 被动模式(PASV):客户端向服务器发送PASY命令,服务器返回效据端口, 客户端主动连接.所有连接都由客户端发起,可穿透防火墙. 主动模式(PORT):客户站向服务器发送PORT命令告知自己监听的站口, 服务器主动连接客户端.若客户端防火墙阻止入站连接,连接将失败. 连接 重置 -->
![](https://cdn.nlark.com/yuque/0/2026/png/42926946/1767612572709-96b31728-b07a-41fe-9ce9-e2acf8fb4493.png)

### 文件管理
功能完整的文件浏览器，支持上传、下载、重命名、删除等操作。

<!-- 这是一张图片，ocr 内容为： -->
![](screenshots/file-manager.png)<!-- 这是一张图片，ocr 内容为：FTP客户端的设计与实现 FTP 主页 Q 新建文件夹 刷新 下载 山上传 副除 搜素文件 连接服务器 连接信息 远程文件 0项 文件管理 状态 操作 名称 大小 服务器 修改时间 用户 传输模式 NO DATA 前往连接 传输队列 协议时序图 等待数据链路建立... 等待协议交互数据 -->
![](https://cdn.nlark.com/yuque/0/2026/png/42926946/1767612589526-ea34ecda-e6ec-4c94-8192-2ab327de7b25.png)

### 传输进度
实时显示文件传输进度，支持多任务并发和断点续传。

<!-- 这是一张图片，ocr 内容为： -->
![](screenshots/transfer-progress.png)<!-- 这是一张图片，ocr 内容为：EP FTP客户端的设计与实现 检测到中新任务,将从 35.9% 糖块上传一演水的旅程:从奏转到西乡茶杯MP4 已中断传输:一滴水的放程:从秦岭到西乡茶杯MP4,进度已保存为31.6% 主页 连接信息 3项 远程文件 连接服务器 文件管理 状态 已连接 修改时间 大小 名称 接作 服务器 LOCALHOST:2121 用户 2026-01-02 12:56 CG11-FLB模拟试题,PDF TESTUSER 预览 662.95 KB 传输模式 被动模式(PASV) 2026-01-01 19:59 你好 0B 预览 断开连接 2026-01-02 12:59 预览 外研社 0B 传输队列 协议时序图 R 已中断 一滴水的放程:从委的到... CLLENT SERVER LOCALHOST:2121 127.0.0.1 偏移量: TOP  G口 地址:212100 2947MD MAN -->
![](https://cdn.nlark.com/yuque/0/2026/png/42926946/1767612667396-0ffce2d4-e43c-478f-97c7-4b292ec11019.png)

### 协议监控
实时监控 FTP 协议交互过程，帮助理解 FTP 通信细节。

<!-- 这是一张图片，ocr 内容为： -->
![](screenshots/protocol-monitor.png)

### 协议序列图
创新的可视化展示，直观呈现客户端与服务器之间的命令交互序列。

<!-- 这是一张图片，ocr 内容为： -->
![](screenshots/protocol-sequence.png)<!-- 这是一张图片，ocr 内容为：是否将2个文件上传到此站点? FTP客户端的设计与实现 FTP 这将从外研社上传所有文件.请仅在信任该网站时才执行此操作. 主页 Q 删除 上传 取消 搜索文件 连接服务器 连接信息 2项 远程文件 文件管理 合 状态 已连接 大小 名称 修改时间 操作 服务器 LOCALHOST:2121 用户 预览 0B 2026-01-0119:59 你好 TESTUSER 传输模式 被动模式(PASV) 青砖与丰碑-皖中山水里的中国之 预览 244.08 MB 2026-01-02 12:50 美MP4 断开连接 传输队列 协议时序图 航中山水学的... 青砖与本砖 SERVER CLLENT LOCALHOST:2121 127.0.0.1 成功 100.0% -->
![](https://cdn.nlark.com/yuque/0/2026/png/42926946/1767612638971-b8a66c5c-de51-4b25-84e4-0eb44c001f36.png)

### 文件预览
支持对部分文件进行预览。

<!-- 这是一张图片，ocr 内容为： -->
![](screenshots/statistics.png)

## 功能特性
+ **完整的 FTP 协议支持**
    - 标准 FTP 连接和认证
    - 主动模式和被动模式切换
    - 二进制和 ASCII 传输模式
+ **文件管理**
    - 文件上传/下载（支持大文件，最大 5GB）
    - 断点续传功能
    - 多线程并发传输
    - 文件重命名、删除、创建目录
    - 文件在线预览（支持 PDF、Word 文档等）
+ **实时监控**
    - WebSocket 实时传输进度更新
    - FTP 协议交互监控
    - 传输速度和状态可视化
    - 3D 协议序列图展示
+ **数据统计**
    - 传输历史记录
    - 统计数据可视化（ECharts）
    - 连接状态监控
+ **用户体验**
    - 现代化 UI 设计（Ant Design Vue）
    - 响应式布局
    - 友好的错误提示

## 技术栈
### 后端
+ **Flask** - Web 框架
+ **Flask-SocketIO** - WebSocket 支持
+ **Python ftplib** - FTP 协议实现
+ **chardet** - 字符编码检测

### 前端
+ **Vue 3** - 前端框架
+ **Ant Design Vue** - UI 组件库
+ **Pinia** - 状态管理
+ **Vue Router** - 路由管理
+ **ECharts** - 数据可视化
+ **Axios** - HTTP 客户端
+ **Socket.IO Client** - WebSocket 客户端
+ **Vite** - 构建工具

## 项目结构
```plain
FTPclient/
├── backend/                 # 后端目录
│   ├── api/                # API 路由
│   │   ├── connection.py   # 连接管理
│   │   ├── directory.py    # 目录操作
│   │   ├── file.py        # 文件操作
│   │   ├── transfer.py    # 文件传输
│   │   └── statistics.py  # 统计数据
│   ├── core/              # 核心功能
│   │   ├── ftp_client.py  # FTP 客户端
│   │   ├── ftp_connection.py  # 连接管理
│   │   └── ftp_transfer.py    # 传输管理
│   ├── services/          # 业务逻辑
│   │   ├── session_manager.py      # 会话管理
│   │   ├── transfer_manager.py     # 传输管理
│   │   └── statistics_manager.py   # 统计管理
│   ├── utils/             # 工具类
│   │   ├── logger.py      # 日志工具
│   │   ├── encoding.py    # 编码处理
│   │   ├── response.py    # 响应工具
│   │   └── protocol_helper.py  # 协议辅助
│   ├── websocket/         # WebSocket 事件
│   ├── app.py            # 应用入口
│   ├── config.ini        # 配置文件
│   └── requirements.txt  # Python 依赖
│
├── frontend/              # 前端目录
│   ├── src/
│   │   ├── api/          # API 接口
│   │   ├── components/   # 组件
│   │   ├── pages/        # 页面
│   │   │   ├── connect/  # 连接页面
│   │   │   ├── files/    # 文件管理页面
│   │   │   └── index/    # 首页
│   │   ├── store/        # 状态管理
│   │   ├── utils/        # 工具函数
│   │   ├── App.vue       # 根组件
│   │   ├── main.js       # 入口文件
│   │   └── router.js     # 路由配置
│   ├── public/           # 静态资源
│   ├── index.html        # HTML 模板
│   ├── vite.config.js    # Vite 配置
│   └── package.json      # 前端依赖
│
├── logs/                  # 日志目录
├── data/                  # 数据存储
├── .gitignore
└── README.md
```

## 快速开始
### 环境要求
+ Python 3.8+
+ Node.js 16+
+ npm 或 yarn

### 后端安装
1. 进入后端目录

```bash
cd backend
```

2. 创建虚拟环境（推荐）

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

3. 安装依赖

```bash
pip install -r requirements.txt
```

4. 配置文件

```bash
# 复制示例配置文件
cp .env.example .env

# 编辑 config.ini 根据需要修改配置
```

5. 启动后端服务

```bash
python app.py
```

后端服务将在 `http://localhost:5000` 启动

### 前端安装
1. 进入前端目录

```bash
cd frontend
```

2. 安装依赖

```bash
npm install
# 或
yarn install
```

3. 启动开发服务器

```bash
npm run dev
# 或
yarn dev
```

前端应用将在 `http://localhost:5173` 启动

## 配置说明
### 后端配置 (backend/config.ini)
```properties
[DEFAULT]
# 服务器设置
host = 0.0.0.0
port = 5000
debug = True

# 文件上传设置
max_upload_size_mb = 5120  # 最大上传文件大小（MB）

# 超时设置
timeout = 30

[FTP]
# FTP 默认设置
default_ftp_host = ftp.example.com
default_ftp_port = 21
passive_mode = True

# 传输设置
transfer_mode = binary
block_size = 8192
max_retries = 3

# 多线程设置
max_workers = 4
```

### 前端配置 (frontend/src/config.js)
```javascript
export default {
  apiBaseUrl: 'http://localhost:5000',
  wsUrl: 'http://localhost:5000'
}
```

## 使用指南
### 1. 连接到 FTP 服务器
1. 打开应用，点击"开始连接"
2. 输入 FTP 服务器信息：
    - 主机地址
    - 端口（默认 21）
    - 用户名
    - 密码
3. 选择连接模式（主动/被动）
4. 点击"连接"按钮

### 2. 文件操作
+ **浏览文件**：在文件列表中浏览服务器文件
+ **上传文件**：点击上传按钮选择本地文件
+ **下载文件**：选择文件后点击下载
+ **删除文件**：选择文件后点击删除
+ **重命名**：右键点击文件选择重命名
+ **创建目录**：点击新建文件夹按钮

### 3. 监控传输
+ 实时查看传输进度
+ 查看传输速度和状态
+ 支持暂停/恢复传输
+ 查看 FTP 协议交互详情

### 4. 统计数据
+ 查看历史传输记录
+ 查看数据统计图表
+ 分析传输性能

## API 文档
### 连接管理
+ `POST /api/connection/connect` - 连接到 FTP 服务器
+ `POST /api/connection/disconnect` - 断开连接
+ `GET /api/connection/status` - 获取连接状态

### 文件操作
+ `GET /api/directory/list` - 列出目录内容
+ `POST /api/directory/change` - 切换目录
+ `POST /api/directory/create` - 创建目录
+ `DELETE /api/directory/delete` - 删除目录

### 文件传输
+ `POST /api/transfer/upload` - 上传文件
+ `POST /api/transfer/download` - 下载文件
+ `DELETE /api/file/delete` - 删除文件
+ `POST /api/file/rename` - 重命名文件

### WebSocket 事件
+ `transfer_progress` - 传输进度更新
+ `protocol_update` - 协议交互更新
+ `connection_status` - 连接状态更新

## 开发指南
### 后端开发
```bash
cd backend
# 安装开发依赖
pip install -r requirements.txt

# 运行测试
python -m pytest tests/

# 启动开发服务器
python app.py
```

### 前端开发
```bash
cd frontend
# 安装依赖
npm install

# 启动开发服务器（支持热重载）
npm run dev

# 构建生产版本
npm run build

# 预览生产构建
npm run preview
```

## 部署
### 后端部署
使用 Gunicorn 部署：

```bash
pip install gunicorn eventlet
gunicorn -k eventlet -w 1 -b 0.0.0.0:5000 app:app
```

### 前端部署
构建生产版本：

```bash
cd frontend
npm run build
```

构建产物在 `frontend/dist` 目录，可以部署到任何静态文件服务器（Nginx、Apache 等）。

## 故障排除
### 常见问题
**Q: 连接 FTP 服务器失败？**

+ 检查服务器地址和端口是否正确
+ 确认用户名和密码正确
+ 尝试切换主动/被动模式

**Q: 文件上传失败？**

+ 检查文件大小是否超过限制（默认 5GB）
+ 确认服务器有足够的存储空间
+ 检查文件权限

**Q: WebSocket 连接失败？**

+ 确认后端服务正常运行
+ 检查防火墙设置
+ 确认 WebSocket 端口未被占用

**Q: 字符编码问题？**

+ 后端自动检测编码（UTF-8、GBK 等）
+ 可在配置文件中调整编码设置

## 许可证
MIT License

## 作者
计算机网络原理课程设计项目

## 致谢
+ [Flask](https://flask.palletsprojects.com/)
+ [Vue.js](https://vuejs.org/)
+ [Ant Design Vue](https://antdv.com/)
+ [ECharts](https://echarts.apache.org/)
+ [Socket.IO](https://socket.io/)

## 联系方式
如有问题或建议，欢迎提交 Issue 或 Pull Request。

---

**Star** 这个项目如果你觉得它有帮助！

