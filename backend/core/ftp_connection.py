"""
FTP Connection Module
处理底层FTP连接
"""

import socket
import re
from typing import Tuple, Optional


class FTPConnection:
    """FTP连接管理类,封装Socket通信"""

    def __init__(self, host: str, port: int = 21, timeout: int = 30):
        """
        初始化FTP连接

        Args:
            host: FTP服务器地址
            port: FTP服务器端口
            timeout: 连接超时时间(秒)
        """
        self.host = host
        self.port = port
        self.timeout = timeout
        self.control_socket: Optional[socket.socket] = None
        self.data_socket: Optional[socket.socket] = None
        self.passive_mode = True
        self.welcome_message = ""
        self.protocol_event_callback = None  # 协议事件回调

    def open_connection(self) -> bool:
        """
        建立控制连接

        Returns:
            bool: 连接成功返回True

        Raises:
            ConnectionError: 连接失败时抛出
            TimeoutError: 连接超时时抛出
        """
        try:
            self.control_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.control_socket.settimeout(self.timeout)
            self.control_socket.connect((self.host, self.port))

            # 接收欢迎消息
            code, message = self.receive_response()
            self.welcome_message = message

            if code != 220:
                raise ConnectionError(f"FTP连接失败: {message}")

            return True
        except socket.timeout:
            raise TimeoutError(f"连接超时: {self.host}:{self.port}")
        except Exception as e:
            raise ConnectionError(f"连接失败: {str(e)}")

    def close_connection(self):
        """关闭控制连接"""
        if self.control_socket:
            try:
                self.send_command('QUIT')
            except:
                pass
            finally:
                self.control_socket.close()
                self.control_socket = None

    def send_command(self, command: str) -> Tuple[int, str]:
        """
        发送FTP命令

        Args:
            command: FTP命令字符串

        Returns:
            tuple: (响应码, 响应消息)
        """
        if not self.control_socket:
            raise ConnectionError("未建立连接")

        # 发送命令
        cmd = f"{command}\r\n".encode('utf-8')
        self.control_socket.sendall(cmd)

        # 触发协议事件回调（发送）
        if self.protocol_event_callback:
            try:
                self.protocol_event_callback('send', command, None)
            except Exception as e:
                # 忽略回调异常，不影响主流程
                pass

        # 接收响应
        code, message = self.receive_response()

        # 触发协议事件回调（接收）
        if self.protocol_event_callback:
            try:
                self.protocol_event_callback('recv', message, code)
            except Exception as e:
                # 忽略回调异常，不影响主流程
                pass

        return code, message

    def receive_response(self) -> Tuple[int, str]:
        """
        接收服务器响应
        支持多行响应 (RFC 959)

        Returns:
            tuple: (响应码, 响应消息)
        """
        if not self.control_socket:
            raise ConnectionError("未建立连接")

        full_response = ""
        last_code = 0

        while True:
            line = b''
            # 逐字符读取直到遇到 \r\n
            while True:
                chunk = self.control_socket.recv(1)
                if not chunk:
                    if line: break
                    raise ConnectionError("连接已断开")
                line += chunk
                if line.endswith(b'\n'):
                    break
            
            # 解码当前行
            try:
                line_str = line.decode('utf-8').rstrip('\r\n')
            except UnicodeDecodeError:
                line_str = line.decode('gbk', errors='ignore').rstrip('\r\n')

            if not line_str:
                continue

            # 解析响应码和标记
            # 格式: 
            #   nnn Message (单行)
            #   nnn-Message (多行开始)
            #   nnn Message (多行结束)
            match = re.match(r'^(\d{3})([ -])(.*)$', line_str)
            if match:
                code = int(match.group(1))
                separator = match.group(2)
                message = match.group(3)

                if full_response:
                    full_response += "\n" + message
                else:
                    full_response = message
                
                # 如果是单行响应 (空格分隔) 或者是多行响应的结束行 (与开始行代码相同且为空格分隔)
                if separator == ' ':
                    if last_code == 0 or code == last_code:
                        return code, full_response
                
                # 记录开始行的响应码
                if last_code == 0:
                    last_code = code
            else:
                # 不符合标准格式的行,作为消息的一部分
                full_response += "\n" + line_str

        return 0, full_response

    def open_data_connection(self, mode: str = 'passive') -> socket.socket:
        """
        建立数据连接

        Args:
            mode: 连接模式, 'passive'或'active'

        Returns:
            socket.socket: 数据连接Socket对象
        """
        if mode == 'passive':
            return self._open_passive_connection()
        else:
            return self._open_active_connection()

    def _open_passive_connection(self) -> socket.socket:
        """建立被动模式数据连接"""
        # 发送PASV命令
        code, message = self.send_command('PASV')

        if code != 227:
            raise ConnectionError(f"进入被动模式失败: {message}")

        # 解析PASV响应获取IP和端口
        # 响应格式: 227 Entering Passive Mode (h1,h2,h3,h4,p1,p2)
        match = re.search(r'\((\d+),(\d+),(\d+),(\d+),(\d+),(\d+)\)', message)
        if not match:
            raise ConnectionError("无法解析PASV响应")

        groups = match.groups()
        host = '.'.join(groups[:4])
        port = int(groups[4]) * 256 + int(groups[5])

        # 建立数据连接
        data_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        data_socket.settimeout(self.timeout)
        data_socket.connect((host, port))

        return data_socket

    def _open_active_connection(self) -> socket.socket:
        """建立主动模式数据连接"""
        # 创建监听socket
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind(('', 0))
        server_socket.listen(1)

        # 获取本地IP和端口
        local_ip = self.control_socket.getsockname()[0]
        local_port = server_socket.getsockname()[1]

        # 构造PORT命令
        ip_parts = local_ip.split('.')
        port_parts = [str(local_port // 256), str(local_port % 256)]
        port_cmd = f"PORT {','.join(ip_parts + port_parts)}"

        # 发送PORT命令
        code, message = self.send_command(port_cmd)

        if code != 200:
            server_socket.close()
            raise ConnectionError(f"PORT命令失败: {message}")

        # 等待服务器连接
        server_socket.settimeout(self.timeout)
        data_socket, _ = server_socket.accept()
        server_socket.close()

        return data_socket

    def close_data_connection(self):
        """关闭数据连接"""
        if self.data_socket:
            self.data_socket.close()
            self.data_socket = None

    def set_protocol_event_callback(self, callback):
        """
        设置协议事件回调函数

        Args:
            callback: 回调函数，签名为 callback(direction, content, code)
                - direction: 'send' | 'recv'
                - content: 命令或响应内容
                - code: 响应码（仅 recv 时有效）
        """
        self.protocol_event_callback = callback
