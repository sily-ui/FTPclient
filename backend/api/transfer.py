"""
Transfer API
传输管理接口
"""

from flask import Blueprint, request, jsonify
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.response import success_response, error_response
from utils.logger import setup_logger

logger = setup_logger('transfer_api')
bp = Blueprint('transfer', __name__, url_prefix='/api/transfer')

# 导入传输管理器
from .file import transfer_manager


@bp.route('/status/<transfer_id>', methods=['GET'])
def get_transfer_status(transfer_id):
    """
    获取传输状态

    Path Params:
        transfer_id: 传输ID

    Returns:
        JSON response with transfer status
    """
    try:
        transfer = transfer_manager.get_transfer_dict(transfer_id)

        if not transfer:
            return jsonify(error_response('传输任务不存在', 404)), 404

        return jsonify(success_response('获取传输状态成功', transfer))

    except Exception as e:
        logger.error(f"获取传输状态失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/list', methods=['GET'])
def list_transfers():
    """
    列出所有传输任务

    Returns:
        JSON response with transfer list
    """
    try:
        transfers = transfer_manager.get_all_transfers()

        return jsonify(success_response('获取传输列表成功', {
            'transfers': transfers
        }))

    except Exception as e:
        logger.error(f"获取传输列表失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/cancel/<transfer_id>', methods=['POST'])
def cancel_transfer(transfer_id):
    """
    取消传输任务

    Path Params:
        transfer_id: 传输ID

    Returns:
        JSON response
    """
    try:
        transfer = transfer_manager.get_transfer(transfer_id)

        if not transfer:
            return jsonify(error_response('传输任务不存在', 404)), 404

        transfer_manager.cancel_transfer(transfer_id)

        logger.info(f"取消传输任务: {transfer_id}")

        return jsonify(success_response('取消传输成功'))

    except Exception as e:
        logger.error(f"取消传输失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500
