"""
Statistics API
统计信息接口
"""

from flask import Blueprint, request, jsonify
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.statistics_manager import statistics_manager
from services.session_manager import SessionManager
from utils.response import success_response, error_response
from utils.logger import setup_logger

logger = setup_logger('statistics_api')
bp = Blueprint('statistics', __name__, url_prefix='/api/statistics')

# 导入会话管理器
from api.connection import session_manager


@bp.route('/dashboard', methods=['GET'])
def get_dashboard():
    """
    获取首页仪表盘数据

    Returns:
        JSON response with dashboard data
    """
    try:
        # 获取活跃连接数
        active_connections = session_manager.get_active_sessions_count()

        # 获取流量统计
        traffic_stats = statistics_manager.get_total_traffic()

        # 获取最近活动
        recent_activities = statistics_manager.get_recent_activities(limit=10)

        # 获取统计摘要
        summary = statistics_manager.get_statistics_summary()

        return jsonify(success_response('获取仪表盘数据成功', {
            'active_connections': active_connections,
            'traffic_stats': traffic_stats,
            'recent_activities': recent_activities,
            'summary': summary
        }))

    except Exception as e:
        logger.error(f"获取仪表盘数据失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/activities', methods=['GET'])
def get_activities():
    """
    获取活动日志

    Query Params:
        limit: 返回数量限制 (默认20)

    Returns:
        JSON response with activity logs
    """
    try:
        limit = request.args.get('limit', 20, type=int)
        activities = statistics_manager.get_recent_activities(limit=limit)

        return jsonify(success_response('获取活动日志成功', {
            'activities': activities
        }))

    except Exception as e:
        logger.error(f"获取活动日志失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/traffic', methods=['GET'])
def get_traffic():
    """
    获取流量历史数据

    Query Params:
        days: 获取最近多少天的数据 (默认7)

    Returns:
        JSON response with traffic history
    """
    try:
        days = request.args.get('days', 7, type=int)
        traffic_history = statistics_manager.get_traffic_history(days=days)

        return jsonify(success_response('获取流量历史成功', {
            'traffic_history': traffic_history
        }))

    except Exception as e:
        logger.error(f"获取流量历史失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/traffic/realtime', methods=['GET'])
def get_realtime_traffic():
    """
    获取实时流量数据

    Query Params:
        minutes: 获取最近多少分钟的数据 (默认5)

    Returns:
        JSON response with realtime traffic data
    """
    try:
        minutes = request.args.get('minutes', 5, type=int)
        realtime_traffic = statistics_manager.get_realtime_traffic(minutes=minutes)

        return jsonify(success_response('获取实时流量数据成功', {
            'realtime_traffic': realtime_traffic
        }))

    except Exception as e:
        logger.error(f"获取实时流量数据失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/storage', methods=['GET'])
def get_storage():
    """
    获取存储空间信息

    Query Params:
        session_id: 会话ID (可选)

    Returns:
        JSON response with storage info
    """
    try:
        session_id = request.args.get('session_id')

        # 如果提供了session_id，尝试获取服务器磁盘空间
        server_storage = None
        if session_id:
            client = session_manager.get_session(session_id)
            if client and client.is_connected():
                try:
                    # 尝试使用 SIZE 命令获取磁盘空间（如果服务器支持）
                    # 注意：标准FTP不支持磁盘空间查询，这里返回模拟数据
                    # 实际应用中可能需要使用扩展命令或其他方式
                    server_storage = {
                        'total_gb': 100,  # 模拟数据
                        'used_gb': 45.6,
                        'free_gb': 54.4,
                        'usage_percent': 45.6
                    }
                except Exception as e:
                    logger.warning(f"获取服务器存储空间失败: {str(e)}")

        # 获取本地统计数据
        local_storage = {
            'total_transfers': statistics_manager.get_statistics_summary()['total_activities'],
            'total_traffic': statistics_manager.get_total_traffic()
        }

        return jsonify(success_response('获取存储信息成功', {
            'server_storage': server_storage,
            'local_storage': local_storage
        }))

    except Exception as e:
        logger.error(f"获取存储信息失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/summary', methods=['GET'])
def get_summary():
    """
    获取统计摘要

    Returns:
        JSON response with statistics summary
    """
    try:
        summary = statistics_manager.get_statistics_summary()

        return jsonify(success_response('获取统计摘要成功', summary))

    except Exception as e:
        logger.error(f"获取统计摘要失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500
