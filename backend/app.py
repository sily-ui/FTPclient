"""
FTP Client Backend Application
主应用入口
"""

from flask import Flask
from flask_cors import CORS
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from websocket.events import socketio
from api import connection, directory, file, transfer, statistics
from utils.logger import setup_logger
import configparser
import os

# 设置日志
logger = setup_logger('app', 'logs/ftp_client.log')


def create_app(config_file='config.ini'):
    """
    创建Flask应用

    Args:
        config_file: 配置文件路径

    Returns:
        Flask app实例
    """
    app = Flask(__name__)

    # 启用CORS
    CORS(app)

    # 加载配置
    config = configparser.ConfigParser()
    if os.path.exists(config_file):
        config.read(config_file, encoding='utf-8')
        logger.info(f"已加载配置文件: {config_file}")
    else:
        logger.warning(f"配置文件不存在: {config_file}, 使用默认配置")

    # 设置密钥
    app.config['SECRET_KEY'] = config.get('DEFAULT', 'secret_key', fallback='ftp-client-secret-key-2025')

    # 设置最大上传文件大小（从配置文件读取，默认5GB）
    max_upload_mb = config.getint('DEFAULT', 'max_upload_size_mb', fallback=5120)
    app.config['MAX_CONTENT_LENGTH'] = max_upload_mb * 1024 * 1024  # 转换为字节
    logger.info(f"最大上传文件大小: {max_upload_mb} MB ({max_upload_mb / 1024:.2f} GB)")

    # 注册蓝图
    app.register_blueprint(connection.bp)
    app.register_blueprint(directory.bp)
    app.register_blueprint(file.bp)
    app.register_blueprint(transfer.bp)
    app.register_blueprint(statistics.bp)

    logger.info("已注册所有API蓝图")

    # 初始化SocketIO
    socketio.init_app(app)
    logger.info("已初始化WebSocket")

    # 根路由
    @app.route('/')
    def index():
        return {
            'name': 'FTP Client API',
            'version': '1.0.0',
            'description': '计算机网络原理课程设计 - FTP客户端后端服务'
        }

    # 健康检查
    @app.route('/health')
    def health():
        return {'status': 'ok'}

    return app


if __name__ == '__main__':
    # 创建必要的目录
    os.makedirs('logs', exist_ok=True)
    os.makedirs('temp', exist_ok=True)

    # 创建应用
    app = create_app()

    # 读取配置
    config = configparser.ConfigParser()
    config.read('config.ini', encoding='utf-8')

    host = config.get('DEFAULT', 'host', fallback='0.0.0.0')
    port = config.getint('DEFAULT', 'port', fallback=5000)
    debug = config.getboolean('DEFAULT', 'debug', fallback=True)

    logger.info(f"启动FTP客户端后端服务: {host}:{port}")
    logger.info(f"调试模式: {debug}")

    # 运行应用
    socketio.run(app, host=host, port=port, debug=debug, allow_unsafe_werkzeug=True)
