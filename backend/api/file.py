"""
File API
文件操作接口
"""

import os
from flask import Blueprint, request, jsonify, send_file
from werkzeug.utils import secure_filename
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.session_manager import SessionManager
from services.transfer_manager import TransferManager
from services.statistics_manager import statistics_manager
from utils.response import success_response, error_response
from utils.logger import setup_logger
from utils.protocol_helper import ensure_protocol_callback

logger = setup_logger('file_api')
bp = Blueprint('file', __name__, url_prefix='/api/file')

# 导入会话管理器和传输管理器
from .connection import session_manager
transfer_manager = TransferManager()


@bp.route('/upload', methods=['POST'])
def upload_file():
    """
    上传文件到FTP服务器

    Form Data:
        session_id: 会话ID
        file: 文件对象
        remote_path: 远程保存路径(可选)
        resume: 是否断点续传(可选)

    Returns:
        JSON response
    """
    try:
        session_id = request.form.get('session_id')
        resume = request.form.get('resume', 'false').lower() == 'true'
        remote_path = request.form.get('remote_path')

        if not session_id:
            return jsonify(error_response('缺少session_id')), 400

        if 'file' not in request.files:
            return jsonify(error_response('缺少文件')), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify(error_response('文件名为空')), 400

        client = session_manager.get_session(session_id)

        if not client:
            return jsonify(error_response('会话不存在或已过期', 404)), 404

        # 确保协议事件回调已注册
        ensure_protocol_callback(client, session_id)

        # 保存到临时文件
        filename = secure_filename(file.filename)
        temp_path = os.path.join('temp', filename)

        os.makedirs('temp', exist_ok=True)
        file.save(temp_path)

        # 获取文件大小
        file_size = os.path.getsize(temp_path)

        # 创建传输任务
        transfer_id = transfer_manager.create_transfer(filename, 'upload', file_size)

        try:
            # 创建进度回调
            progress_callback = transfer_manager.create_progress_callback(transfer_id)

            # 开始传输
            transfer_manager.start_transfer(transfer_id)

            if remote_path is None:
                remote_path = filename

            # 上传文件
            if resume:
                client.upload_with_resume(temp_path, remote_path, progress_callback)
            else:
                client.upload(temp_path, remote_path, progress_callback)

            # 完成传输
            transfer_manager.complete_transfer(transfer_id, True)

            # 记录流量和活动日志
            session_info = session_manager.get_session_info(session_id)
            server_name = session_info['server_info']['host'] if session_info else 'unknown'
            statistics_manager.record_traffic(upload_bytes=file_size)
            statistics_manager.add_activity_log(
                action='upload',
                server=server_name,
                details=f"成功上传文件 {filename} ({round(file_size / 1024 / 1024, 2)} MB)",
                status='success'
            )

            logger.info(f"上传文件成功: {filename} -> {remote_path}")

            return jsonify(success_response('上传成功', {
                'filename': filename,
                'size': file_size,
                'remote_path': remote_path,
                'transfer_id': transfer_id
            }))

        except Exception as e:
            transfer_manager.complete_transfer(transfer_id, False, str(e))
            # 记录失败日志
            session_info = session_manager.get_session_info(session_id)
            server_name = session_info['server_info']['host'] if session_info else 'unknown'
            statistics_manager.add_activity_log(
                action='upload',
                server=server_name,
                details=f"上传文件 {filename} 失败: {str(e)}",
                status='failed'
            )
            raise

        finally:
            # 清理临时文件
            if os.path.exists(temp_path):
                os.remove(temp_path)

    except FileNotFoundError as e:
        logger.error(f"文件不存在: {str(e)}")
        return jsonify(error_response(f'文件不存在: {str(e)}', 404)), 404
    except PermissionError as e:
        logger.error(f"权限不足: {str(e)}")
        return jsonify(error_response(f'权限不足: {str(e)}', 403)), 403
    except Exception as e:
        logger.error(f"上传文件失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/download', methods=['POST'])
def download_file():
    """
    下载文件从FTP服务器

    Request JSON:
        {
            "session_id": "uuid-string",
            "remote_path": "/home/user/file.txt",
            "resume": false
        }

    Returns:
        File stream
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        remote_path = data.get('remote_path')
        resume = data.get('resume', False)

        if not session_id or not remote_path:
            return jsonify(error_response('缺少必要参数')), 400

        client = session_manager.get_session(session_id)

        if not client:
            return jsonify(error_response('会话不存在或已过期', 404)), 404

        # 获取文件名
        filename = os.path.basename(remote_path)
        local_path = os.path.join('temp', filename)

        os.makedirs('temp', exist_ok=True)

        # 获取文件大小
        try:
            file_size = client.get_file_size(remote_path)
        except:
            file_size = 0

        # 检测本地文件偏移量（用于断点续传）
        offset = 0
        if resume and os.path.exists(local_path):
            offset = os.path.getsize(local_path)
            logger.info(f"检测到本地文件，偏移量: {offset} bytes ({round(offset/file_size*100, 1)}%)")

        # 创建传输任务（带偏移量信息）
        transfer_id = transfer_manager.create_transfer(filename, 'download', file_size, offset)

        try:
            # 创建进度回调
            progress_callback = transfer_manager.create_progress_callback(transfer_id)

            # 开始传输
            transfer_manager.start_transfer(transfer_id)

            # 下载文件
            if resume:
                client.download_with_resume(remote_path, local_path, progress_callback)
            else:
                client.download(remote_path, local_path, progress_callback)

            # 完成传输
            transfer_manager.complete_transfer(transfer_id, True)

            # 记录流量和活动日志
            session_info = session_manager.get_session_info(session_id)
            server_name = session_info['server_info']['host'] if session_info else 'unknown'
            statistics_manager.record_traffic(download_bytes=file_size)
            statistics_manager.add_activity_log(
                action='download',
                server=server_name,
                details=f"成功下载文件 {filename} ({round(file_size / 1024 / 1024, 2)} MB)",
                status='success'
            )

            logger.info(f"下载文件成功: {remote_path} -> {local_path}")

            # 发送文件
            return send_file(
                local_path,
                as_attachment=True,
                download_name=filename
            )

        except Exception as e:
            transfer_manager.complete_transfer(transfer_id, False, str(e))
            # 记录失败日志
            session_info = session_manager.get_session_info(session_id)
            server_name = session_info['server_info']['host'] if session_info else 'unknown'
            statistics_manager.add_activity_log(
                action='download',
                server=server_name,
                details=f"下载文件 {filename} 失败: {str(e)}",
                status='failed'
            )
            raise

    except FileNotFoundError as e:
        logger.error(f"文件不存在: {str(e)}")
        return jsonify(error_response(f'文件不存在: {str(e)}', 404)), 404
    except Exception as e:
        logger.error(f"下载文件失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/offset', methods=['GET'])
def get_file_offset():
    """
    获取文件偏移量（用于断点续传）

    Query Params:
        session_id: 会话ID
        remote_path: 远程文件路径

    Returns:
        JSON response with file size (offset)
    """
    try:
        session_id = request.args.get('session_id')
        remote_path = request.args.get('remote_path')

        if not session_id or not remote_path:
            return jsonify(error_response('缺少必要参数')), 400

        client = session_manager.get_session(session_id)

        if not client:
            return jsonify(error_response('会话不存在或已过期', 404)), 404

        # 获取远程文件大小
        try:
            file_size = client.get_file_size(remote_path)
            logger.info(f"远程文件 {remote_path} 大小: {file_size} bytes")

            return jsonify(success_response('获取文件偏移量成功', {
                'remote_path': remote_path,
                'offset': file_size,
                'size': file_size
            }))
        except FileNotFoundError:
            # 文件不存在，偏移量为 0
            return jsonify(success_response('文件不存在', {
                'remote_path': remote_path,
                'offset': 0,
                'size': 0
            }))
        except Exception as e:
            logger.error(f"获取文件大小失败: {str(e)}")
            return jsonify(error_response(f'获取文件大小失败: {str(e)}', 500)), 500

    except Exception as e:
        logger.error(f"获取文件偏移量失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/delete', methods=['DELETE'])
def delete_file():
    """
    删除远程文件

    Request JSON:
        {
            "session_id": "uuid-string",
            "remote_path": "/home/user/file.txt"
        }

    Returns:
        JSON response
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        remote_path = data.get('remote_path')

        if not session_id or not remote_path:
            return jsonify(error_response('缺少必要参数')), 400

        client = session_manager.get_session(session_id)

        if not client:
            return jsonify(error_response('会话不存在或已过期', 404)), 404

        # 删除文件
        client.delete_file(remote_path)

        # 记录活动日志
        session_info = session_manager.get_session_info(session_id)
        server_name = session_info['server_info']['host'] if session_info else 'unknown'
        filename = os.path.basename(remote_path)
        statistics_manager.add_activity_log(
            action='delete',
            server=server_name,
            details=f"成功删除文件 {filename}",
            status='success'
        )

        logger.info(f"删除文件: {remote_path}")

        return jsonify(success_response('删除文件成功'))

    except FileNotFoundError as e:
        logger.error(f"文件不存在: {str(e)}")
        return jsonify(error_response(f'文件不存在: {str(e)}', 404)), 404
    except PermissionError as e:
        logger.error(f"权限不足: {str(e)}")
        return jsonify(error_response(f'权限不足: {str(e)}', 403)), 403
    except Exception as e:
        logger.error(f"删除文件失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/rename', methods=['PUT'])
def rename_file():
    """
    重命名远程文件

    Request JSON:
        {
            "session_id": "uuid-string",
            "old_name": "old_file.txt",
            "new_name": "new_file.txt"
        }

    Returns:
        JSON response
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        old_name = data.get('old_name')
        new_name = data.get('new_name')

        if not session_id or not old_name or not new_name:
            return jsonify(error_response('缺少必要参数')), 400

        client = session_manager.get_session(session_id)

        if not client:
            return jsonify(error_response('会话不存在或已过期', 404)), 404

        # 重命名文件
        client.rename_file(old_name, new_name)

        logger.info(f"重命名文件: {old_name} -> {new_name}")

        return jsonify(success_response('重命名成功'))

    except FileNotFoundError as e:
        logger.error(f"文件不存在: {str(e)}")
        return jsonify(error_response(f'文件不存在: {str(e)}', 404)), 404
    except FileExistsError as e:
        logger.error(f"文件已存在: {str(e)}")
        return jsonify(error_response(f'新文件名已存在: {str(e)}', 409)), 409
    except PermissionError as e:
        logger.error(f"权限不足: {str(e)}")
        return jsonify(error_response(f'权限不足: {str(e)}', 403)), 403
    except Exception as e:
        logger.error(f"重命名文件失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/info', methods=['GET'])
def get_file_info():
    """
    获取文件信息

    Query Params:
        session_id: 会话ID
        remote_path: 文件路径

    Returns:
        JSON response with file info
    """
    try:
        session_id = request.args.get('session_id')
        remote_path = request.args.get('remote_path')

        if not session_id or not remote_path:
            return jsonify(error_response('缺少必要参数')), 400

        client = session_manager.get_session(session_id)

        if not client:
            return jsonify(error_response('会话不存在或已过期', 404)), 404

        # 获取文件大小
        size = client.get_file_size(remote_path)
        filename = os.path.basename(remote_path)

        logger.info(f"获取文件信息: {remote_path}")

        return jsonify(success_response('获取文件信息成功', {
            'name': filename,
            'size': size,
            'path': remote_path
        }))

    except FileNotFoundError as e:
        logger.error(f"文件不存在: {str(e)}")
        return jsonify(error_response(f'文件不存在: {str(e)}', 404)), 404
    except Exception as e:
        logger.error(f"获取文件信息失败: {str(e)}")
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500


@bp.route('/preview', methods=['GET'])
def preview_file():
    """
    预览文件内容（文本或图片）

    Query Params:
        session_id: 会话ID
        remote_path: 文件路径
        preview: 是否为预览模式(true/false)

    Returns:
        File content or JSON response
    """
    local_path = None
    try:
        session_id = request.args.get('session_id')
        remote_path = request.args.get('remote_path')

        if not session_id or not remote_path:
            return jsonify(error_response('缺少必要参数')), 400

        client = session_manager.get_session(session_id)

        if not client:
            return jsonify(error_response('会话不存在或已过期', 404)), 404

        # 获取文件名
        filename = os.path.basename(remote_path)
        local_path = os.path.join('temp', filename)

        os.makedirs('temp', exist_ok=True)

        # 下载文件到临时目录
        try:
            client.download(remote_path, local_path)
        except Exception as e:
            logger.error(f"下载预览文件失败: {str(e)}")
            return jsonify(error_response(f'无法下载文件: {str(e)}', 400)), 400

        # 检查文件类型
        file_ext = os.path.splitext(filename)[1].lower()

        # 图片文件
        if file_ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']:
            response = send_file(
                local_path,
                mimetype=f'image/{file_ext[1:]}'
            )
            # 发送后删除临时文件
            @response.call_on_close
            def cleanup():
                if os.path.exists(local_path):
                    try:
                        os.remove(local_path)
                    except:
                        pass
            return response

        # PDF文件
        if file_ext == '.pdf':
            response = send_file(
                local_path,
                mimetype='application/pdf'
            )
            # 发送后删除临时文件
            @response.call_on_close
            def cleanup():
                if os.path.exists(local_path):
                    try:
                        os.remove(local_path)
                    except:
                        pass
            return response

        # Word文档
        if file_ext in ['.doc', '.docx']:
            mimetype = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' if file_ext == '.docx' else 'application/msword'
            response = send_file(
                local_path,
                mimetype=mimetype
            )
            # 发送后删除临时文件
            @response.call_on_close
            def cleanup():
                if os.path.exists(local_path):
                    try:
                        os.remove(local_path)
                    except:
                        pass
            return response

        # Excel文档
        if file_ext in ['.xls', '.xlsx']:
            mimetype = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' if file_ext == '.xlsx' else 'application/vnd.ms-excel'
            response = send_file(
                local_path,
                mimetype=mimetype
            )
            # 发送后删除临时文件
            @response.call_on_close
            def cleanup():
                if os.path.exists(local_path):
                    try:
                        os.remove(local_path)
                    except:
                        pass
            return response

        # 文本文件 - 返回前1KB内容
        # 支持了更多的文本文件类型
        text_extensions = ['.txt', '.log', '.csv', '.json', '.xml', '.html', '.css', '.js', '.py', '.java', '.md', '.markdown', '.c', '.cpp', '.h', '.java', '.go', '.rs', '.rb', '.php', '.sh', '.bash', '.yaml', '.yml', '.toml', '.ini', '.conf', '.sql', '.r']
        if file_ext in text_extensions:
            try:
                with open(local_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read(1024)  # 读取前1KB

                size = os.path.getsize(local_path)

                # 立即删除临时文件
                if os.path.exists(local_path):
                    try:
                        os.remove(local_path)
                    except:
                        pass

                return jsonify(success_response('获取文本预览成功', {
                    'content': content,
                    'type': 'text',
                    'filename': filename,
                    'size': size
                }))
            except Exception as e:
                logger.error(f"读取文本文件失败: {str(e)}")
                # 出错时也删除临时文件
                if local_path and os.path.exists(local_path):
                    try:
                        os.remove(local_path)
                    except:
                        pass
                return jsonify(error_response(f'无法读取文件内容: {str(e)}', 400)), 400

        # 其他文件 - 返回文件信息
        else:
            size = os.path.getsize(local_path) if os.path.exists(local_path) else 0

            # 删除临时文件
            if local_path and os.path.exists(local_path):
                try:
                    os.remove(local_path)
                except:
                    pass

            return jsonify(success_response('不支持该文件类型预览', {
                'type': 'other',
                'filename': filename,
                'extension': file_ext,
                'size': size,
                'message': '请下载文件后使用相应应用打开'
            })), 400

    except FileNotFoundError as e:
        logger.error(f"文件不存在: {str(e)}")
        # 清理临时文件
        if local_path and os.path.exists(local_path):
            try:
                os.remove(local_path)
            except:
                pass
        return jsonify(error_response(f'文件不存在: {str(e)}', 404)), 404
    except Exception as e:
        logger.error(f"预览文件失败: {str(e)}")
        # 清理临时文件
        if local_path and os.path.exists(local_path):
            try:
                os.remove(local_path)
            except:
                pass
        return jsonify(error_response(f'错误: {str(e)}', 500)), 500
