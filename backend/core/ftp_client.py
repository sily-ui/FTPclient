"""
FTP Client Core Module
主FTP客户端类
"""

import os
import re
from datetime import datetime
from typing import List, Dict, Callable, Optional
from concurrent.futures import ThreadPoolExecutor
from .ftp_connection import FTPConnection
from .ftp_transfer import FileTransfer


class FTPClient:
    """FTP客户端核心类,提供完整的FTP操作功能"""

    def __init__(self, encoding: str = 'utf-8', timeout: int = 30):
        """
        初始化FTP客户端实例

        Args:
            encoding: 字符编码,默认为'utf-8'
            timeout: 连接超时时间(秒)
        """
        self.encoding = encoding
        self.timeout = timeout
        self.connection: Optional[FTPConnection] = None
        self.transfer: Optional[FileTransfer] = None
        self.transfer_mode = 'binary'
        self._connected = False

    def connect(self, host: str, port: int = 21, passive: bool = True) -> bool:
        """
        连接到FTP服务器

        Args:
            host: FTP服务器地址
            port: FTP服务器端口
            passive: 是否使用被动模式

        Returns:
            bool: 连接成功返回True
        """
        try:
            self.connection = FTPConnection(host, port, self.timeout)
            self.connection.passive_mode = passive
            self.connection.open_connection()
            self.transfer = FileTransfer(self.connection)
            self._connected = True
            return True
        except Exception as e:
            self._connected = False
            raise ConnectionError(f"连接失败: {str(e)}")

    def disconnect(self) -> bool:
        """断开与FTP服务器的连接"""
        if self.connection:
            self.connection.close_connection()
            self._connected = False
        return True

    def is_connected(self) -> bool:
        """检查是否已连接到服务器"""
        return self._connected

    def login(self, username: str, password: str = '') -> bool:
        """
        使用用户名和密码登录FTP服务器

        Args:
            username: 用户名
            password: 密码

        Returns:
            bool: 登录成功返回True
        """
        if not self.connection:
            raise ConnectionError("未建立连接")

        try:
            # 发送USER命令
            code, message = self.connection.send_command(f'USER {username}')

            if code == 230:
                # 无需密码
                return True
            elif code == 331:
                # 需要密码
                code, message = self.connection.send_command(f'PASS {password}')
                if code == 230:
                    return True
                else:
                    raise PermissionError(f"登录失败: {message}")
            else:
                raise PermissionError(f"用户名错误: {message}")

        except Exception as e:
            raise PermissionError(f"认证失败: {str(e)}")

    def logout(self) -> bool:
        """注销当前用户"""
        return self.disconnect()

    def list_directory(self, path: str = '.') -> List[Dict]:
        """
        列出指定目录的文件和子目录

        Args:
            path: 目录路径

        Returns:
            list[dict]: 文件信息列表
        """
        if not self.connection:
            raise ConnectionError("未建立连接")

        try:
            # 打开数据连接（根据当前模式）
            mode = 'passive' if self.connection.passive_mode else 'active'
            data_socket = self.connection.open_data_connection(mode)

            # 发送LIST命令
            code, message = self.connection.send_command(f'LIST {path}')

            if code not in (125, 150):
                raise IOError(f"列出目录失败: {message}")

            # 接收目录列表
            data = b''
            while True:
                chunk = data_socket.recv(8192)
                if not chunk:
                    break
                data += chunk

            data_socket.close()

            # 接收完成响应
            code, message = self.connection.receive_response()

            # 解析目录列表
            try:
                listing = data.decode('utf-8')
            except UnicodeDecodeError:
                listing = data.decode('gbk', errors='ignore')

            return self._parse_list_output(listing)

        except Exception as e:
            raise IOError(f"列出目录失败: {str(e)}")

    def _parse_list_output(self, listing: str) -> List[Dict]:
        """解析LIST命令输出"""
        files = []
        lines = listing.strip().split('\n')
        current_year = datetime.now().year

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Unix格式: drwxr-xr-x 2 user group 4096 Dec 30 10:00 filename
            match = re.match(
                r'^([d\-][rwx\-]{9})\s+\d+\s+(\S+)\s+(\S+)\s+(\d+)\s+'
                r'(\w+\s+\d+\s+[\d:]+)\s+(.+)$',
                line
            )

            if match:
                perms, owner, group, size, date_str, name = match.groups()

                # 解析时间：可能是 "Dec 30 10:30" 或 "Dec 30  2023"
                try:
                    # 尝试解析带时间的格式（当年文件）
                    if ':' in date_str:
                        # 格式：Dec 30 10:30
                        parsed_date = datetime.strptime(f"{date_str} {current_year}", "%b %d %H:%M %Y")
                        # 如果解析的日期在未来，说明是去年的文件
                        if parsed_date > datetime.now():
                            parsed_date = datetime.strptime(f"{date_str} {current_year - 1}", "%b %d %H:%M %Y")
                        formatted_date = parsed_date.strftime("%Y-%m-%d %H:%M")
                    else:
                        # 格式：Dec 30  2023
                        parsed_date = datetime.strptime(date_str, "%b %d  %Y")
                        formatted_date = parsed_date.strftime("%Y-%m-%d")
                except:
                    # 解析失败，使用原始字符串
                    formatted_date = date_str

                file_info = {
                    'name': name,
                    'type': 'directory' if perms[0] == 'd' else 'file',
                    'size': int(size),
                    'permissions': perms,
                    'owner': owner,
                    'group': group,
                    'modified': formatted_date
                }
                files.append(file_info)

        return files

    def change_directory(self, path: str) -> bool:
        """切换当前工作目录"""
        if not self.connection:
            raise ConnectionError("未建立连接")

        code, message = self.connection.send_command(f'CWD {path}')

        if code == 250:
            return True
        else:
            raise FileNotFoundError(f"目录不存在: {path}")

    def get_current_directory(self) -> str:
        """获取当前工作目录"""
        if not self.connection:
            raise ConnectionError("未建立连接")

        code, message = self.connection.send_command('PWD')

        if code == 257:
            # 响应格式: 257 "/home/user" is current directory
            match = re.search(r'"([^"]+)"', message)
            if match:
                return match.group(1)

        return '/'

    def make_directory(self, directory_name: str) -> bool:
        """在远程服务器创建新目录"""
        if not self.connection:
            raise ConnectionError("未建立连接")

        code, message = self.connection.send_command(f'MKD {directory_name}')

        if code == 257:
            return True
        else:
            raise IOError(f"创建目录失败: {message}")

    def remove_directory(self, directory_name: str) -> bool:
        """删除远程服务器上的目录"""
        if not self.connection:
            raise ConnectionError("未建立连接")

        code, message = self.connection.send_command(f'RMD {directory_name}')

        if code == 250:
            return True
        else:
            raise IOError(f"删除目录失败: {message}")

    def upload(self, local_path: str, remote_path: Optional[str] = None, callback: Optional[Callable] = None) -> bool:
        """上传本地文件到FTP服务器"""
        if not self.transfer:
            raise ConnectionError("未建立连接")

        if remote_path is None:
            remote_path = os.path.basename(local_path)

        return self.transfer.upload_file(local_path, remote_path, callback)

    def download(self, remote_path: str, local_path: Optional[str] = None, callback: Optional[Callable] = None) -> bool:
        """从FTP服务器下载文件到本地"""
        if not self.transfer:
            raise ConnectionError("未建立连接")

        if local_path is None:
            local_path = os.path.basename(remote_path)

        return self.transfer.download_file(remote_path, local_path, callback)

    def delete_file(self, remote_path: str) -> bool:
        """删除远程服务器上的文件"""
        if not self.connection:
            raise ConnectionError("未建立连接")

        code, message = self.connection.send_command(f'DELE {remote_path}')

        if code == 250:
            return True
        else:
            raise IOError(f"删除文件失败: {message}")

    def rename_file(self, old_name: str, new_name: str) -> bool:
        """重命名远程服务器上的文件"""
        if not self.connection:
            raise ConnectionError("未建立连接")

        # 发送RNFR命令
        code, message = self.connection.send_command(f'RNFR {old_name}')

        if code != 350:
            raise IOError(f"重命名失败: {message}")

        # 发送RNTO命令
        code, message = self.connection.send_command(f'RNTO {new_name}')

        if code == 250:
            return True
        else:
            raise IOError(f"重命名失败: {message}")

    def get_file_size(self, remote_path: str) -> int:
        """获取远程文件大小"""
        if not self.connection:
            raise ConnectionError("未建立连接")

        code, message = self.connection.send_command(f'SIZE {remote_path}')

        if code == 213:
            return int(message)
        else:
            raise FileNotFoundError(f"文件不存在: {remote_path}")

    def set_transfer_mode(self, mode: str) -> bool:
        """设置文件传输模式"""
        if mode == 'binary':
            self.transfer_mode = 'binary'
            if self.connection:
                code, message = self.connection.send_command('TYPE I')
                return code == 200
        elif mode == 'ascii':
            self.transfer_mode = 'ascii'
            if self.connection:
                code, message = self.connection.send_command('TYPE A')
                return code == 200
        else:
            raise ValueError(f"不支持的传输模式: {mode}")

        return True

    def get_transfer_mode(self) -> str:
        """获取当前传输模式"""
        return self.transfer_mode

    def upload_with_resume(self, local_path: str, remote_path: Optional[str] = None, callback: Optional[Callable] = None) -> bool:
        """支持断点续传的上传功能"""
        if not self.transfer:
            raise ConnectionError("未建立连接")

        if remote_path is None:
            remote_path = os.path.basename(local_path)

        # 检查远程文件是否存在
        try:
            remote_size = self.get_file_size(remote_path)
        except:
            remote_size = 0

        # 如果远程文件不存在或大小为0,直接上传
        if remote_size == 0:
            return self.upload(local_path, remote_path, callback)
        else:
            # 断点续传
            return self.transfer.resume_upload(local_path, remote_path, remote_size, callback)

    def download_with_resume(self, remote_path: str, local_path: Optional[str] = None, callback: Optional[Callable] = None) -> bool:
        """支持断点续传的下载功能"""
        if not self.transfer:
            raise ConnectionError("未建立连接")

        if local_path is None:
            local_path = os.path.basename(remote_path)

        # 检查本地文件是否存在
        if os.path.exists(local_path):
            local_size = os.path.getsize(local_path)
        else:
            local_size = 0

        # 如果本地文件不存在或大小为0,直接下载
        if local_size == 0:
            return self.download(remote_path, local_path, callback)
        else:
            # 断点续传
            return self.transfer.resume_download(remote_path, local_path, local_size, callback)

    def batch_download(self, file_list: List[str], local_directory: str, max_workers: int = 4, callback: Optional[Callable] = None) -> Dict[str, bool]:
        """
        多线程批量下载文件

        Args:
            file_list: 远程文件路径列表
            local_directory: 本地保存目录
            max_workers: 最大并发线程数
            callback: 进度回调函数

        Returns:
            dict: 下载结果
        """
        if not os.path.exists(local_directory):
            os.makedirs(local_directory)

        results = {}

        def download_single_file(remote_path):
            try:
                local_path = os.path.join(local_directory, os.path.basename(remote_path))
                self.download(remote_path, local_path, callback)
                return remote_path, True
            except Exception as e:
                return remote_path, False

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(download_single_file, file) for file in file_list]

            for future in futures:
                file, success = future.result()
                results[file] = success

        return results
