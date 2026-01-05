"""
简单的本地FTP服务器 - 用于测试FTP客户端
监听地址: localhost:2121 (Windows上端口21需要管理员权限)
测试账户: testuser / testpass
"""

import os
from pyftpdlib.authorizers import DummyAuthorizer
from pyftpdlib.handlers import FTPHandler
from pyftpdlib.servers import FTPServer

# 创建授权器
authorizer = DummyAuthorizer()

# 添加测试用户
# 参数: 用户名, 密码, 主目录, 权限
authorizer.add_user(
    'testuser',
    'testpass',
    'D:\\Python练习\\FTPclient\\test_ftp_root',  # 注意：需要先创建这个目录
    perm='elradfmw'  # 所有权限
)

# 也可以添加匿名用户
authorizer.add_anonymous(
    'D:\\Python练习\\FTPclient\\test_ftp_root',
    perm='elr'  # 只读权限
)

# 创建FTP处理器
handler = FTPHandler
handler.authorizer = authorizer

# 设置欢迎消息
handler.banner = "欢迎使用本地FTP测试服务器"

# 创建FTP服务器
# 注意: Windows上端口21需要管理员权限
# 如果没有管理员权限，使用2121端口替代
# 使用 127.0.0.1 而不是 localhost 来确保使用 IPv4
ftpd = FTPServer(("127.0.0.1", 2121), handler)

print("=" * 50)
print("本地FTP服务器已启动")
print("=" * 50)
print("监听地址: localhost:2121")
print("用户名: testuser")
print("密码: testpass")
print("匿名用户: anonymous / (无密码)")
print("=" * 50)
print("按 Ctrl+C 停止服务器")
print("=" * 50)

try:
    ftpd.serve_forever()
except KeyboardInterrupt:
    print("\n服务器已停止")
