"""
Connection API
连接管理接口
"""

from flask import Blueprint, request, jsonify
import sys
import os
import time
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.ftp_client import FTPClient
from services.session_manager import SessionManager
from services.statistics_manager import statistics_manager
from utils.response import success_response, error_response
from utils.logger import setup_logger
from utils.protocol_helper import ensure_protocol_callback, unregister_protocol_callback

logger = setup_logger('connection_api')
bp = Blueprint('connection', __name__, url_prefix='/api/connection')

# 全局会话管理器
session_manager = SessionManager()


@bp.route('/connect', methods=['POST'])
def connect():
    """
    连接到FTP服务器

    Request JSON:
        {
            "host": "ftp.example.com",
            "port": 21,
            "username": "user",
            "password": "password",
            "passive": true
        }

    Returns:
        JSON response with session_id and server_info
    """
    try:
        data = request.get_json()

        host = data.get('host')
        port = data.get('port', 21)
        username = data.get('username')
        password = data.get('password', '')
        passive = data.get('passive', True)

        if not host or not username:
            return jsonify(error_response('缺少必要参数')), 400

        # 创建FTP客户端
        client = FTPClient()

        # 连接服务器
        client.connect(host, port, passive)
        logger.info(f"连接到FTP服务器: {host}:{port}")

        # 先创建会话，获取正式 session_id
        server_info = {
            'host': host,
            'port': port,
            'welcome_message': client.connection.welcome_message if client.connection else ''
        }
        session_id = session_manager.create_session(client, server_info)
        logger.info(f"会话已创建: session_id={session_id}")

        # 注册协议事件回调
        ensure_protocol_callback(client, session_id)

        # 登录（此时回调已注册，会捕获 USER/PASS 命令）
        client.login(username, password)
        logger.info(f"用户 {username} 登录成功")

        # 获取客户端 IP
        client_ip = request.remote_addr

        # 记录活动日志
        statistics_manager.add_activity_log(
            action='connect',
            server=f"{host}:{port}",
            details=f"用户 {username} 成功连接到服务器",
            status='success'
        )

        return jsonify(success_response('连接成功', {
            'session_id': session_id,
            'server_info': server_info,
            'client_ip': client_ip
        }))

    except ConnectionError as e:
        logger.error(f"连接失败: {str(e)}")
        # 记录失败日志
        statistics_manager.add_activity_log(
            action='connect',
            server=f"{data.get('host', 'unknown')}:{data.get('port', 21)}",
            details=f"连接失败: {str(e)}",
            status='failed'
        )
        return jsonify(error_response(f'连接失败: {str(e)}', 500)), 500
    except PermissionError as e:
        logger.error(f"认证失败: {str(e)}")
        # 记录失败日志
        statistics_manager.add_activity_log(
            action='connect',
            server=f"{data.get('host', 'unknown')}:{data.get('port', 21)}",
            details=f"认证失败: {str(e)}",
            status='failed'
        )
        return jsonify(error_response(f'认证失败: {str(e)}', 401)), 401
    except Exception as e:
        logger.error(f"未知错误: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/disconnect', methods=['POST'])
def disconnect():
    """
    断开FTP连接

    Request JSON:
        {
            "session_id": "uuid-string"
        }

    Returns:
        JSON response
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')

        if not session_id:
            return jsonify(error_response('缺少session_id')), 400

        # 获取会话信息用于日志
        session_info = session_manager.get_session_info(session_id)
        server_name = 'unknown'
        if session_info:
            server_name = session_info['server_info']['host']

        # 移除会话
        success = session_manager.remove_session(session_id)

        if success:
            # 取消注册协议事件回调
            unregister_protocol_callback(session_id)

            logger.info(f"会话 {session_id} 已断开连接")
            # 记录活动日志
            statistics_manager.add_activity_log(
                action='disconnect',
                server=server_name,
                details=f"成功断开与服务器的连接",
                status='success'
            )
            return jsonify(success_response('断开连接成功'))
        else:
            return jsonify(error_response('会话不存在', 404)), 404

    except Exception as e:
        logger.error(f"断开连接失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/status', methods=['GET'])
def get_status():
    """
    获取连接状态

    Query Params:
        session_id: 会话ID

    Returns:
        JSON response with connection status
    """
    try:
        session_id = request.args.get('session_id')

        if not session_id:
            return jsonify(error_response('缺少session_id')), 400

        client = session_manager.get_session(session_id)

        if not client:
            return jsonify(error_response('会话不存在或已过期', 404)), 404

        # 获取当前目录
        current_directory = '/'
        try:
            if client.is_connected():
                current_directory = client.get_current_directory()
        except:
            pass

        session_info = session_manager.get_session_info(session_id)

        return jsonify(success_response('获取状态成功', {
            'connected': client.is_connected(),
            'server': session_info['server_info']['host'] if session_info else '',
            'current_directory': current_directory
        }))

    except Exception as e:
        logger.error(f"获取状态失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500
