"""
WebSocket Events
实时通信事件处理
"""

from flask_socketio import SocketIO, emit, join_room, leave_room
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.logger import setup_logger

logger = setup_logger('websocket')

# 创建SocketIO实例
socketio = SocketIO(cors_allowed_origins="*")


@socketio.on('connect')
def handle_connect():
    """处理客户端连接"""
    logger.info(f"WebSocket客户端已连接")
    emit('connection_status', {'connected': True})


@socketio.on('disconnect')
def handle_disconnect():
    """处理客户端断开连接"""
    logger.info(f"WebSocket客户端已断开连接")


@socketio.on('join_room')
def handle_join_room(data):
    """处理加入房间请求"""
    room = data.get('room')
    if room:
        join_room(room)
        logger.info(f"客户端已加入房间: {room}")
        emit('room_joined', {'room': room})
    else:
        logger.warning("join_room 请求缺少 room 参数")


@socketio.on('subscribe_transfer')
def handle_subscribe_transfer(data):
    """订阅传输进度更新"""
    transfer_id = data.get('transfer_id')
    if transfer_id:
        join_room(f'transfer_{transfer_id}')
        logger.info(f"客户端订阅传输: {transfer_id}")
        emit('subscribed', {'transfer_id': transfer_id})


@socketio.on('unsubscribe_transfer')
def handle_unsubscribe_transfer(data):
    """取消订阅传输进度"""
    transfer_id = data.get('transfer_id')
    if transfer_id:
        leave_room(f'transfer_{transfer_id}')
        logger.info(f"客户端取消订阅传输: {transfer_id}")


def emit_transfer_progress(transfer_id, data):
    """
    发送传输进度更新

    Args:
        transfer_id: 传输ID
        data: 进度数据
    """
    socketio.emit('transfer_progress', data, room=f'transfer_{transfer_id}')


def emit_transfer_complete(transfer_id, data):
    """
    发送传输完成通知

    Args:
        transfer_id: 传输ID
        data: 完成数据
    """
    socketio.emit('transfer_complete', data, room=f'transfer_{transfer_id}')


def emit_transfer_error(transfer_id, data):
    """
    发送传输错误通知

    Args:
        transfer_id: 传输ID
        data: 错误数据
    """
    socketio.emit('transfer_error', data, room=f'transfer_{transfer_id}')


def emit_connection_status(session_id, connected, reason=None):
    """
    发送连接状态变化

    Args:
        session_id: 会话ID
        connected: 是否已连接
        reason: 原因
    """
    data = {
        'connected': connected,
        'reason': reason
    }
    socketio.emit('connection_status', data, room=f'session_{session_id}')


def emit_protocol_event(session_id, data):
    """
    发送协议事件到前端

    Args:
        session_id: 会话ID
        data: {
            'direction': 'send' | 'recv',
            'content': 命令或响应内容,
            'code': 响应码（仅 recv）,
            'timestamp': Unix 时间戳
        }
    """
    room = f'session_{session_id}'
    logger.info(f"📤 推送协议事件到房间 {room}: {data.get('direction')} {data.get('content')[:30]}")
    socketio.emit('protocol_event', data, room=room)
    logger.debug(f"✅ 协议事件已推送")
