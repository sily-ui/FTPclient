"""
Encoding Module
编码处理模块
"""

import chardet
from typing import List


def detect_encoding(data: bytes) -> str:
    """
    检测数据的字符编码

    Args:
        data: 字节数据

    Returns:
        str: 检测到的编码名称
    """
    result = chardet.detect(data)
    return result['encoding'] or 'utf-8'


def safe_decode(data: bytes, encodings: List[str] = None) -> str:
    """
    尝试使用多种编码解码数据

    Args:
        data: 字节数据
        encodings: 尝试的编码列表

    Returns:
        str: 解码后的字符串

    Raises:
        UnicodeDecodeError: 所有编码都失败时抛出
    """
    if encodings is None:
        encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']

    for encoding in encodings:
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue

    # 如果都失败,使用检测到的编码
    try:
        detected_encoding = detect_encoding(data)
        return data.decode(detected_encoding, errors='ignore')
    except:
        # 最后兜底,使用latin-1(永远不会失败)
        return data.decode('latin-1', errors='ignore')


def safe_encode(text: str, encoding: str = 'utf-8', fallback: str = 'gbk') -> bytes:
    """
    安全地编码字符串

    Args:
        text: 字符串
        encoding: 首选编码
        fallback: 备用编码

    Returns:
        bytes: 编码后的字节数据
    """
    try:
        return text.encode(encoding)
    except UnicodeEncodeError:
        try:
            return text.encode(fallback)
        except:
            return text.encode('utf-8', errors='ignore')


def convert_filename_encoding(filename: str, from_encoding: str, to_encoding: str) -> str:
    """
    转换文件名编码

    Args:
        filename: 文件名
        from_encoding: 源编码
        to_encoding: 目标编码

    Returns:
        str: 转换后的文件名
    """
    try:
        # 先编码为字节,再用新编码解码
        encoded = filename.encode(from_encoding)
        return encoded.decode(to_encoding)
    except:
        return filename
