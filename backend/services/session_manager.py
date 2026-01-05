"""
Session Manager
会话管理模块
"""

import uuid
from typing import Dict, Optional
from datetime import datetime, timedelta
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.ftp_client import FTPClient
from utils.protocol_helper import ensure_protocol_callback


class SessionManager:
    """会话管理器,管理FTP客户端会话"""

    def __init__(self, session_timeout: int = 3600):
        """
        初始化会话管理器

        Args:
            session_timeout: 会话超时时间(秒)
        """
        self._sessions: Dict[str, Dict] = {}
        self._timeout = session_timeout

    def create_session(self, client: FTPClient, server_info: dict) -> str:
        """
        创建新会话

        Args:
            client: FTP客户端实例
            server_info: 服务器信息

        Returns:
            str: 会话ID
        """
        session_id = str(uuid.uuid4())
        self._sessions[session_id] = {
            'client': client,
            'server_info': server_info,
            'created_at': datetime.now(),
            'last_access': datetime.now()
        }
        return session_id

    def get_session(self, session_id: str) -> Optional[FTPClient]:
        """
        获取会话

        Args:
            session_id: 会话ID

        Returns:
            FTPClient: FTP客户端实例,不存在返回None
        """
        if session_id not in self._sessions:
            return None

        session = self._sessions[session_id]

        # 检查会话是否过期
        if self._is_expired(session):
            self.remove_session(session_id)
            return None

        # 更新最后访问时间
        session['last_access'] = datetime.now()

        client = session['client']

        # 自动确保协议事件回调已注册
        if client:
            ensure_protocol_callback(client, session_id)

        return client

    def get_session_info(self, session_id: str) -> Optional[dict]:
        """获取会话信息"""
        if session_id not in self._sessions:
            return None

        session = self._sessions[session_id]
        if self._is_expired(session):
            self.remove_session(session_id)
            return None

        return {
            'session_id': session_id,
            'server_info': session['server_info'],
            'created_at': session['created_at'].isoformat(),
            'last_access': session['last_access'].isoformat()
        }

    def remove_session(self, session_id: str) -> bool:
        """
        移除会话

        Args:
            session_id: 会话ID

        Returns:
            bool: 移除成功返回True
        """
        if session_id in self._sessions:
            session = self._sessions[session_id]
            client = session['client']

            # 断开FTP连接
            if client and client.is_connected():
                client.disconnect()

            del self._sessions[session_id]
            return True

        return False

    def cleanup_expired_sessions(self):
        """清理过期会话"""
        expired_sessions = []

        for session_id, session in self._sessions.items():
            if self._is_expired(session):
                expired_sessions.append(session_id)

        for session_id in expired_sessions:
            self.remove_session(session_id)

    def _is_expired(self, session: dict) -> bool:
        """检查会话是否过期"""
        last_access = session['last_access']
        return datetime.now() - last_access > timedelta(seconds=self._timeout)

    def get_active_sessions_count(self) -> int:
        """获取活动会话数量"""
        return len(self._sessions)
