# 快速截图指南

按照以下步骤快速完成应用截图：

## 准备工作

1. **启动应用**
   ```bash
   # 终端 1 - 启动后端
   cd backend
   python app.py

   # 终端 2 - 启动前端
   cd frontend
   npm run dev
   ```

2. **准备测试环境**
   - 确保有可用的 FTP 测试服务器
   - 准备一些测试文件用于上传/下载演示

## 截图清单

按照以下顺序拍摄截图：

### 1️⃣ home.png - 主界面
- 打开 `http://localhost:5173`
- 确保已连接到 FTP 服务器
- 展示完整的仪表盘，包括：
  - 连接状态区域
  - 实时传输信息
  - 统计数据图表
- 截取完整窗口

### 2️⃣ connect.png - 连接界面
- 点击"开始连接"或访问连接页面
- 填写 FTP 服务器信息（使用示例数据）：
  - 主机: ftp.example.com
  - 端口: 21
  - 用户名: demo_user
  - 密码: ••••••••
- 显示主动/被动模式选项
- 截取连接表单区域

### 3️⃣ file-manager.png - 文件管理
- 连接成功后进入文件管理页面
- 确保显示多个文件和文件夹
- 包含以下元素：
  - 面包屑导航
  - 文件列表（名称、大小、修改日期）
  - 操作按钮（上传、下载、删除等）
  - 文件图标
- 截取文件管理完整界面

### 4️⃣ transfer-progress.png - 传输进度
- 开始上传或下载一个文件
- 捕捉传输进行中的画面
- 显示：
  - 进度条（最好 30%-70% 之间）
  - 传输速度
  - 剩余时间
  - 暂停/恢复按钮
- 如果可能，显示多个并发传输

### 5️⃣ protocol-monitor.png - 协议监控
- 打开协议监控面板
- 确保有足够的命令记录（至少 10 条）
- 显示：
  - FTP 命令（如 USER, PASS, LIST, RETR 等）
  - 服务器响应（如 220, 230, 150 等）
  - 时间戳
  - 完整的交互历史
- 截取监控面板

### 6️⃣ protocol-sequence.png - 3D 协议序列图
- 打开 3D 协议序列可视化界面
- 确保有完整的命令序列
- 调整视角以展示最佳 3D 效果
- 显示：
  - 客户端和服务器节点
  - 命令流动方向
  - 3D 立体效果
- 截取完整的 3D 视图

### 7️⃣ statistics.png - 数据统计
- 打开统计页面
- 确保有一些历史数据
- 显示：
  - ECharts 图表（柱状图、折线图等）
  - 传输历史记录
  - 统计摘要信息
- 截取完整的统计界面

## 截图技巧

1. **清晰度**: 确保文字清晰可读
2. **数据真实性**: 使用真实但非敏感的数据
3. **美观性**: 选择界面最美观的时刻截图
4. **完整性**: 包含足够的信息展示功能
5. **统一性**: 保持截图风格一致

## 文件命名和保存

```bash
screenshots/
├── home.png
├── connect.png
├── file-manager.png
├── transfer-progress.png
├── protocol-monitor.png
├── protocol-sequence.png
└── statistics.png
```

## 推荐的截图工具

- **Windows**: Snip & Sketch (`Win + Shift + S`)
- **macOS**: 截图 (`Cmd + Shift + 4`)
- **跨平台**:
  - ShareX (Windows)
  - Flameshot (Linux)
  - Lightshot (多平台)

## 完成后

1. 检查所有截图文件是否存在
2. 确认文件名正确
3. 运行以下命令提交：
   ```bash
   git add screenshots/
   git commit -m "Add application screenshots"
   git push
   ```

4. 在 GitHub 上查看 README 确认截图显示正常

祝你截图顺利！如有问题，请参考 `screenshots/README.md` 获取更多详细信息。
