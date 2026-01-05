"""
Response Module
响应格式化模块
"""

from typing import Any, Optional


def create_response(code: int, message: str, data: Any = None, error: str = None) -> dict:
    """
    创建统一格式的响应

    Args:
        code: 响应码
        message: 响应消息
        data: 响应数据
        error: 错误信息

    Returns:
        dict: 响应字典
    """
    response = {
        'code': code,
        'message': message
    }

    if data is not None:
        response['data'] = data

    if error is not None:
        response['error'] = error

    return response


def success_response(message: str = 'Success', data: Any = None) -> dict:
    """
    创建成功响应

    Args:
        message: 成功消息
        data: 响应数据

    Returns:
        dict: 响应字典
    """
    return create_response(200, message, data=data)


def error_response(message: str, code: int = 400, error: str = None) -> dict:
    """
    创建错误响应

    Args:
        message: 错误消息
        code: 错误码
        error: 详细错误信息

    Returns:
        dict: 响应字典
    """
    return create_response(code, message, error=error)
