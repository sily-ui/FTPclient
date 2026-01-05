"""
Directory API
目录操作接口
"""

from flask import Blueprint, request, jsonify
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.session_manager import SessionManager
from utils.response import success_response, error_response
from utils.logger import setup_logger

logger = setup_logger('directory_api')
bp = Blueprint('directory', __name__, url_prefix='/api/directory')

# 导入会话管理器
from .connection import session_manager


@bp.route('/list', methods=['GET'])
def list_directory():
    """
    列出目录内容

    Query Params:
        session_id: 会话ID
        path: 目录路径(可选,默认当前目录)

    Returns:
        JSON response with file list
    """
    try:
        session_id = request.args.get('session_id')
        path = request.args.get('path', '.')

        if not session_id:
            return jsonify(error_response('缺少session_id')), 400

        client = session_manager.get_session(session_id)

        if not client:
            return jsonify(error_response('会话不存在或已过期', 404)), 404

        # 列出目录
        files = client.list_directory(path)
        current_path = client.get_current_directory()

        logger.info(f"列出目录: {path}, 找到 {len(files)} 个文件")

        return jsonify(success_response('获取目录列表成功', {
            'path': current_path,
            'files': files
        }))

    except FileNotFoundError as e:
        logger.error(f"目录不存在: {str(e)}")
        return jsonify(error_response(f'目录不存在: {str(e)}', 404)), 404
    except Exception as e:
        logger.error(f"列出目录失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/change', methods=['POST'])
def change_directory():
    """
    切换工作目录

    Request JSON:
        {
            "session_id": "uuid-string",
            "path": "/home/user/documents"
        }

    Returns:
        JSON response
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        path = data.get('path')

        if not session_id or not path:
            return jsonify(error_response('缺少必要参数')), 400

        client = session_manager.get_session(session_id)

        if not client:
            return jsonify(error_response('会话不存在或已过期', 404)), 404

        # 切换目录
        client.change_directory(path)
        current_directory = client.get_current_directory()

        logger.info(f"切换目录到: {current_directory}")

        return jsonify(success_response('切换目录成功', {
            'current_directory': current_directory
        }))

    except FileNotFoundError as e:
        logger.error(f"目录不存在: {str(e)}")
        return jsonify(error_response(f'目录不存在: {str(e)}', 404)), 404
    except Exception as e:
        logger.error(f"切换目录失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/create', methods=['POST'])
def create_directory():
    """
    创建目录

    Request JSON:
        {
            "session_id": "uuid-string",
            "directory_name": "new_folder"
        }

    Returns:
        JSON response
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        directory_name = data.get('directory_name')

        if not session_id or not directory_name:
            return jsonify(error_response('缺少必要参数')), 400

        client = session_manager.get_session(session_id)

        if not client:
            return jsonify(error_response('会话不存在或已过期', 404)), 404

        # 创建目录
        client.make_directory(directory_name)

        logger.info(f"创建目录: {directory_name}")

        return jsonify(success_response('创建目录成功'))

    except PermissionError as e:
        logger.error(f"权限不足: {str(e)}")
        return jsonify(error_response(f'权限不足: {str(e)}', 403)), 403
    except FileExistsError as e:
        logger.error(f"目录已存在: {str(e)}")
        return jsonify(error_response(f'目录已存在: {str(e)}', 409)), 409
    except Exception as e:
        logger.error(f"创建目录失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/remove', methods=['DELETE'])
def remove_directory():
    """
    删除目录

    Request JSON:
        {
            "session_id": "uuid-string",
            "directory_name": "old_folder"
        }

    Returns:
        JSON response
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        directory_name = data.get('directory_name')

        if not session_id or not directory_name:
            return jsonify(error_response('缺少必要参数')), 400

        client = session_manager.get_session(session_id)

        if not client:
            return jsonify(error_response('会话不存在或已过期', 404)), 404

        # 删除目录
        client.remove_directory(directory_name)

        logger.info(f"删除目录: {directory_name}")

        return jsonify(success_response('删除目录成功'))

    except FileNotFoundError as e:
        logger.error(f"目录不存在: {str(e)}")
        return jsonify(error_response(f'目录不存在: {str(e)}', 404)), 404
    except PermissionError as e:
        logger.error(f"权限不足: {str(e)}")
        return jsonify(error_response(f'权限不足: {str(e)}', 403)), 403
    except Exception as e:
        logger.error(f"删除目录失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500
