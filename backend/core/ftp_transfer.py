"""
File Transfer Module
处理文件上传下载和断点续传
"""

import os
import hashlib
from typing import Callable, Optional
from .ftp_connection import FTPConnection


class FileTransfer:
    """文件传输类,处理文件上传下载和进度管理"""

    def __init__(self, connection: FTPConnection, block_size: int = 8192):
        """
        初始化文件传输对象

        Args:
            connection: FTP连接对象
            block_size: 传输块大小(字节)
        """
        self.connection = connection
        self.block_size = block_size

    def upload_file(self, local_path: str, remote_path: str, callback: Optional[Callable] = None) -> bool:
        """
        上传文件

        Args:
            local_path: 本地文件路径
            remote_path: 远程文件路径
            callback: 进度回调函数 callback(bytes_transferred, total_bytes)

        Returns:
            bool: 上传成功返回True
        """
        if not os.path.exists(local_path):
            raise FileNotFoundError(f"本地文件不存在: {local_path}")

        file_size = os.path.getsize(local_path)
        bytes_transferred = 0

        try:
            # 设置二进制模式
            self.connection.send_command('TYPE I')

            # 打开数据连接（根据当前模式）
            mode = 'passive' if self.connection.passive_mode else 'active'
            data_socket = self.connection.open_data_connection(mode)

            # 发送STOR命令
            code, message = self.connection.send_command(f'STOR {remote_path}')

            if code not in (125, 150):
                raise IOError(f"上传失败: {message}")

            # 传输文件
            with open(local_path, 'rb') as f:
                while True:
                    chunk = f.read(self.block_size)
                    if not chunk:
                        break

                    data_socket.sendall(chunk)
                    bytes_transferred += len(chunk)

                    # 调用进度回调
                    if callback:
                        callback(bytes_transferred, file_size)

            # 关闭数据连接
            data_socket.close()

            # 接收完成响应
            try:
                code, message = self.connection.receive_response()

                if code != 226:
                    raise IOError(f"上传未完成: {message}")
            except Exception as response_error:
                # 如果接收响应失败，验证文件是否真的上传成功
                print(f"⚠️ 接收226响应失败: {response_error}")
                print(f"🔍 验证远程文件是否存在: {remote_path}")

                try:
                    # 使用SIZE命令验证文件大小
                    verify_code, verify_message = self.connection.send_command(f'SIZE {remote_path}')

                    if verify_code == 213:
                        remote_size = int(verify_message)
                        print(f"✅ 远程文件大小: {remote_size} bytes, 本地文件: {file_size} bytes")

                        # 如果远程文件大小匹配，认为上传成功
                        if remote_size == file_size:
                            print(f"✅ 文件大小匹配，上传实际已成功")
                            return True
                        else:
                            raise IOError(f"文件大小不匹配: 远程={remote_size}, 本地={file_size}")
                    else:
                        # SIZE命令失败，重新抛出原始错误
                        raise response_error
                except Exception as verify_error:
                    print(f"❌ 验证失败: {verify_error}")
                    raise response_error  # 抛出原始的接收响应错误

            return True

        except Exception as e:
            raise IOError(f"上传文件失败: {str(e)}")

    def download_file(self, remote_path: str, local_path: str, callback: Optional[Callable] = None) -> bool:
        """
        下载文件

        Args:
            remote_path: 远程文件路径
            local_path: 本地保存路径
            callback: 进度回调函数

        Returns:
            bool: 下载成功返回True
        """
        try:
            # 获取远程文件大小
            code, message = self.connection.send_command(f'SIZE {remote_path}')
            file_size = int(message) if code == 213 else 0

            bytes_transferred = 0

            # 设置二进制模式
            self.connection.send_command('TYPE I')

            # 打开数据连接（根据当前模式）
            mode = 'passive' if self.connection.passive_mode else 'active'
            data_socket = self.connection.open_data_connection(mode)

            # 发送RETR命令
            code, message = self.connection.send_command(f'RETR {remote_path}')

            if code not in (125, 150):
                raise IOError(f"下载失败: {message}")

            # 接收文件
            with open(local_path, 'wb') as f:
                while True:
                    chunk = data_socket.recv(self.block_size)
                    if not chunk:
                        break

                    f.write(chunk)
                    bytes_transferred += len(chunk)

                    # 调用进度回调
                    if callback:
                        callback(bytes_transferred, file_size)

            # 关闭数据连接
            data_socket.close()

            # 接收完成响应
            try:
                code, message = self.connection.receive_response()

                if code != 226:
                    raise IOError(f"下载未完成: {message}")
            except Exception as response_error:
                # 如果接收响应失败，验证文件是否真的下载成功
                print(f"⚠️ 接收226响应失败: {response_error}")
                print(f"🔍 验证本地文件是否完整: {local_path}")

                try:
                    # 验证本地文件大小
                    if os.path.exists(local_path):
                        actual_size = os.path.getsize(local_path)
                        print(f"✅ 本地文件大小: {actual_size} bytes, 预期: {file_size} bytes")

                        # 如果文件大小匹配或预期大小为0，认为下载成功
                        if file_size == 0 or actual_size == file_size:
                            print(f"✅ 文件大小匹配，下载实际已成功")
                            return True
                        else:
                            raise IOError(f"文件大小不匹配: 实际={actual_size}, 预期={file_size}")
                    else:
                        raise response_error
                except Exception as verify_error:
                    print(f"❌ 验证失败: {verify_error}")
                    raise response_error

            return True

        except Exception as e:
            raise IOError(f"下载文件失败: {str(e)}")

    def resume_upload(self, local_path: str, remote_path: str, offset: int, callback: Optional[Callable] = None) -> bool:
        """
        从指定位置继续上传

        Args:
            local_path: 本地文件路径
            remote_path: 远程文件路径
            offset: 断点位置(字节)
            callback: 进度回调函数

        Returns:
            bool: 上传成功返回True
        """
        if not os.path.exists(local_path):
            raise FileNotFoundError(f"本地文件不存在: {local_path}")

        file_size = os.path.getsize(local_path)
        bytes_transferred = offset

        try:
            # 设置二进制模式
            self.connection.send_command('TYPE I')

            # 设置断点位置
            code, message = self.connection.send_command(f'REST {offset}')
            if code != 350:
                raise IOError(f"设置断点失败: {message}")

            # 打开数据连接（根据当前模式）
            mode = 'passive' if self.connection.passive_mode else 'active'
            data_socket = self.connection.open_data_connection(mode)

            # 发送STOR命令
            code, message = self.connection.send_command(f'STOR {remote_path}')

            if code not in (125, 150):
                raise IOError(f"上传失败: {message}")

            # 从断点位置开始传输
            with open(local_path, 'rb') as f:
                f.seek(offset)
                while True:
                    chunk = f.read(self.block_size)
                    if not chunk:
                        break

                    data_socket.sendall(chunk)
                    bytes_transferred += len(chunk)

                    if callback:
                        callback(bytes_transferred, file_size)

            data_socket.close()

            # 接收完成响应
            try:
                code, message = self.connection.receive_response()

                if code != 226:
                    raise IOError(f"上传未完成: {message}")
            except Exception as response_error:
                # 如果接收响应失败，验证文件是否真的上传成功
                print(f"⚠️ 接收226响应失败: {response_error}")
                print(f"🔍 验证远程文件是否存在: {remote_path}")

                try:
                    # 使用SIZE命令验证文件大小
                    verify_code, verify_message = self.connection.send_command(f'SIZE {remote_path}')

                    if verify_code == 213:
                        remote_size = int(verify_message)
                        print(f"✅ 远程文件大小: {remote_size} bytes, 本地文件: {file_size} bytes")

                        # 如果远程文件大小匹配，认为上传成功
                        if remote_size == file_size:
                            print(f"✅ 文件大小匹配，断点续传实际已成功")
                            return True
                        else:
                            raise IOError(f"文件大小不匹配: 远程={remote_size}, 本地={file_size}")
                    else:
                        # SIZE命令失败，重新抛出原始错误
                        raise response_error
                except Exception as verify_error:
                    print(f"❌ 验证失败: {verify_error}")
                    raise response_error  # 抛出原始的接收响应错误

            return True

        except Exception as e:
            raise IOError(f"断点续传上传失败: {str(e)}")

    def resume_download(self, remote_path: str, local_path: str, offset: int, callback: Optional[Callable] = None) -> bool:
        """
        从指定位置继续下载

        Args:
            remote_path: 远程文件路径
            local_path: 本地保存路径
            offset: 断点位置(字节)
            callback: 进度回调函数

        Returns:
            bool: 下载成功返回True
        """
        try:
            # 获取远程文件大小
            code, message = self.connection.send_command(f'SIZE {remote_path}')
            file_size = int(message) if code == 213 else 0

            bytes_transferred = offset

            # 设置二进制模式
            self.connection.send_command('TYPE I')

            # 设置断点位置
            code, message = self.connection.send_command(f'REST {offset}')
            if code != 350:
                raise IOError(f"设置断点失败: {message}")

            # 打开数据连接（根据当前模式）
            mode = 'passive' if self.connection.passive_mode else 'active'
            data_socket = self.connection.open_data_connection(mode)

            # 发送RETR命令
            code, message = self.connection.send_command(f'RETR {remote_path}')

            if code not in (125, 150):
                raise IOError(f"下载失败: {message}")

            # 以追加模式打开文件
            with open(local_path, 'ab') as f:
                while True:
                    chunk = data_socket.recv(self.block_size)
                    if not chunk:
                        break

                    f.write(chunk)
                    bytes_transferred += len(chunk)

                    if callback:
                        callback(bytes_transferred, file_size)

            data_socket.close()

            # 接收完成响应
            try:
                code, message = self.connection.receive_response()

                if code != 226:
                    raise IOError(f"下载未完成: {message}")
            except Exception as response_error:
                # 如果接收响应失败，验证文件是否真的下载成功
                print(f"⚠️ 接收226响应失败: {response_error}")
                print(f"🔍 验证本地文件是否完整: {local_path}")

                try:
                    # 验证本地文件大小
                    if os.path.exists(local_path):
                        actual_size = os.path.getsize(local_path)
                        print(f"✅ 本地文件大小: {actual_size} bytes, 预期: {file_size} bytes")

                        # 如果文件大小匹配或预期大小为0，认为下载成功
                        if file_size == 0 or actual_size == file_size:
                            print(f"✅ 文件大小匹配，断点续传下载实际已成功")
                            return True
                        else:
                            raise IOError(f"文件大小不匹配: 实际={actual_size}, 预期={file_size}")
                    else:
                        raise response_error
                except Exception as verify_error:
                    print(f"❌ 验证失败: {verify_error}")
                    raise response_error

            return True

        except Exception as e:
            raise IOError(f"断点续传下载失败: {str(e)}")

    def calculate_checksum(self, file_path: str, algorithm: str = 'md5') -> str:
        """
        计算文件校验和

        Args:
            file_path: 文件路径
            algorithm: 算法, 'md5'或'sha256'

        Returns:
            str: 文件校验和(十六进制字符串)
        """
        if algorithm == 'md5':
            hash_obj = hashlib.md5()
        elif algorithm == 'sha256':
            hash_obj = hashlib.sha256()
        else:
            raise ValueError(f"不支持的算法: {algorithm}")

        with open(file_path, 'rb') as f:
            while True:
                chunk = f.read(self.block_size)
                if not chunk:
                    break
                hash_obj.update(chunk)

        return hash_obj.hexdigest()
