"""
Protocol Event Helper
协议事件回调辅助函数
"""

import time
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from websocket.events import emit_protocol_event
from utils.logger import setup_logger

logger = setup_logger('protocol_helper')

# 存储已注册回调的 session_id
_registered_sessions = set()


def ensure_protocol_callback(client, session_id):
    """
    确保 FTP 客户端已注册协议事件回调

    Args:
        client: FTPClient 实例
        session_id: 会话 ID

    Returns:
        bool: 是否成功注册
    """
    # 如果已经注册过，跳过
    if session_id in _registered_sessions:
        logger.debug(f"Session {session_id[:8]} 已注册回调，跳过")
        return True

    if not client or not client.connection:
        logger.warning(f"无法注册回调: client 或 connection 为 None")
        return False

    # 定义回调函数
    def protocol_callback(direction, content, code):
        try:
            emit_protocol_event(session_id, {
                'direction': direction,
                'content': content,
                'code': code,
                'timestamp': time.time()
            })
            logger.info(f"[协议事件 {session_id[:8]}] {direction}: {content[:50] if len(content) > 50 else content}")
        except Exception as e:
            logger.error(f"协议事件推送失败: {str(e)}")

    # 注册回调
    client.connection.set_protocol_event_callback(protocol_callback)
    _registered_sessions.add(session_id)
    logger.info(f"✅ 协议事件回调已注册: session={session_id[:8]}")

    return True


def unregister_protocol_callback(session_id):
    """
    取消注册协议事件回调

    Args:
        session_id: 会话 ID
    """
    if session_id in _registered_sessions:
        _registered_sessions.remove(session_id)
        logger.info(f"已取消注册: session={session_id[:8]}")
