"""
Statistics Manager
统计管理模块 - 用于记录和查询系统统计信息
"""

import json
import os
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from threading import Lock
from dataclasses import dataclass, asdict


@dataclass
class ActivityLog:
    """活动日志数据类"""
    id: str
    timestamp: datetime
    action: str  # 'connect', 'disconnect', 'upload', 'download', 'delete', 'error'
    server: str
    details: str
    status: str  # 'success', 'failed'

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'action': self.action,
            'server': self.server,
            'details': self.details,
            'status': self.status
        }


@dataclass
class TrafficRecord:
    """流量记录数据类"""
    timestamp: datetime
    upload_bytes: int
    download_bytes: int

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'timestamp': self.timestamp.isoformat(),
            'upload_bytes': self.upload_bytes,
            'download_bytes': self.download_bytes,
            'upload_mb': round(self.upload_bytes / (1024 * 1024), 2),
            'download_mb': round(self.download_bytes / (1024 * 1024), 2)
        }


class StatisticsManager:
    """统计管理器 - 管理系统统计信息"""

    _instance = None
    _lock = Lock()

    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """初始化统计管理器"""
        if hasattr(self, '_initialized'):
            return

        self._initialized = True
        self._activity_logs: List[ActivityLog] = []
        self._traffic_records: List[TrafficRecord] = []
        self._current_session_traffic = {
            'upload_bytes': 0,
            'download_bytes': 0
        }
        self._data_file = 'data/statistics.json'
        self._load_data()

    def _load_data(self):
        """从文件加载历史数据"""
        try:
            if os.path.exists(self._data_file):
                with open(self._data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                    # 加载活动日志
                    for log_data in data.get('activity_logs', []):
                        log = ActivityLog(
                            id=log_data['id'],
                            timestamp=datetime.fromisoformat(log_data['timestamp']),
                            action=log_data['action'],
                            server=log_data['server'],
                            details=log_data['details'],
                            status=log_data['status']
                        )
                        self._activity_logs.append(log)

                    # 加载流量记录
                    for record_data in data.get('traffic_records', []):
                        record = TrafficRecord(
                            timestamp=datetime.fromisoformat(record_data['timestamp']),
                            upload_bytes=record_data['upload_bytes'],
                            download_bytes=record_data['download_bytes']
                        )
                        self._traffic_records.append(record)

        except Exception as e:
            print(f"加载统计数据失败: {e}")

    def _save_data(self):
        """保存数据到文件"""
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self._data_file), exist_ok=True)

            data = {
                'activity_logs': [log.to_dict() for log in self._activity_logs[-1000:]],  # 只保存最近1000条
                'traffic_records': [record.to_dict() for record in self._traffic_records[-500:]]  # 只保存最近500条
            }

            with open(self._data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

        except Exception as e:
            print(f"保存统计数据失败: {e}")

    def add_activity_log(self, action: str, server: str, details: str, status: str = 'success'):
        """
        添加活动日志

        Args:
            action: 操作类型
            server: 服务器地址
            details: 详细信息
            status: 状态
        """
        with self._lock:
            log = ActivityLog(
                id=f"{datetime.now().timestamp()}",
                timestamp=datetime.now(),
                action=action,
                server=server,
                details=details,
                status=status
            )
            self._activity_logs.append(log)

            # 只保留最近1000条日志
            if len(self._activity_logs) > 1000:
                self._activity_logs = self._activity_logs[-1000:]

            self._save_data()

    def get_recent_activities(self, limit: int = 20) -> List[dict]:
        """
        获取最近的活动日志

        Args:
            limit: 返回数量限制

        Returns:
            活动日志列表
        """
        with self._lock:
            recent_logs = self._activity_logs[-limit:]
            recent_logs.reverse()  # 最新的在前面
            return [log.to_dict() for log in recent_logs]

    def record_traffic(self, upload_bytes: int = 0, download_bytes: int = 0):
        """
        记录流量数据

        Args:
            upload_bytes: 上传字节数
            download_bytes: 下载字节数
        """
        with self._lock:
            # 累加到当前会话
            self._current_session_traffic['upload_bytes'] += upload_bytes
            self._current_session_traffic['download_bytes'] += download_bytes

            # 每10MB或每小时记录一次
            total = self._current_session_traffic['upload_bytes'] + self._current_session_traffic['download_bytes']
            should_record = False

            # 检查是否达到记录阈值
            if total >= 10 * 1024 * 1024:  # 10MB
                should_record = True
            elif not self._traffic_records:
                should_record = True
            elif (datetime.now() - self._traffic_records[-1].timestamp) >= timedelta(hours=1):
                should_record = True

            if should_record and total > 0:
                record = TrafficRecord(
                    timestamp=datetime.now(),
                    upload_bytes=self._current_session_traffic['upload_bytes'],
                    download_bytes=self._current_session_traffic['download_bytes']
                )
                self._traffic_records.append(record)

                # 只保留最近500条记录
                if len(self._traffic_records) > 500:
                    self._traffic_records = self._traffic_records[-500:]

                self._save_data()

    def get_traffic_history(self, days: int = 7) -> List[dict]:
        """
        获取流量历史数据

        Args:
            days: 获取最近多少天的数据

        Returns:
            流量记录列表
        """
        with self._lock:
            cutoff_time = datetime.now() - timedelta(days=days)
            recent_records = [
                record for record in self._traffic_records
                if record.timestamp >= cutoff_time
            ]
            return [record.to_dict() for record in recent_records]

    def get_current_traffic(self) -> dict:
        """
        获取当前实时流量数据

        Returns:
            当前实时流量信息
        """
        with self._lock:
            # 返回当前会话的流量数据
            return {
                'upload_bytes': self._current_session_traffic['upload_bytes'],
                'download_bytes': self._current_session_traffic['download_bytes'],
                'upload_speed': 0,  # 这里应该根据最近的传输速度计算
                'download_speed': 0,
                'timestamp': datetime.now().isoformat()
            }

    def get_realtime_traffic(self, minutes: int = 5) -> List[dict]:
        """
        获取实时流量数据（最近几分钟的数据点）

        Args:
            minutes: 获取最近多少分钟的数据

        Returns:
            实时流量数据列表
        """
        with self._lock:
            # 返回当前流量数据点
            # 这里应该从实时传输数据中获取，但现在返回当前值
            return [{
                'upload_bytes': self._current_session_traffic['upload_bytes'],
                'download_bytes': self._current_session_traffic['download_bytes'],
                'upload_speed': 0,
                'download_speed': 0,
                'timestamp': datetime.now().isoformat()
            }]

    def update_session_traffic(self, upload_bytes: int = 0, download_bytes: int = 0):
        """
        更新当前会话的流量数据

        Args:
            upload_bytes: 上传字节数
            download_bytes: 下载字节数
        """
        with self._lock:
            self._current_session_traffic['upload_bytes'] += upload_bytes
            self._current_session_traffic['download_bytes'] += download_bytes

    def get_total_traffic(self) -> dict:
        """
        获取总流量统计

        Returns:
            总流量信息
        """
        with self._lock:
            total_upload = sum(record.upload_bytes for record in self._traffic_records)
            total_download = sum(record.download_bytes for record in self._traffic_records)

            # 加上当前会话的流量
            total_upload += self._current_session_traffic['upload_bytes']
            total_download += self._current_session_traffic['download_bytes']

            return {
                'total_upload_bytes': total_upload,
                'total_download_bytes': total_download,
                'total_upload_mb': round(total_upload / (1024 * 1024), 2),
                'total_download_mb': round(total_download / (1024 * 1024), 2),
                'total_upload_gb': round(total_upload / (1024 * 1024 * 1024), 2),
                'total_download_gb': round(total_download / (1024 * 1024 * 1024), 2)
            }

    def get_statistics_summary(self) -> dict:
        """
        获取统计摘要

        Returns:
            统计摘要信息
        """
        with self._lock:
            # 计算今天的流量
            today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            today_records = [
                record for record in self._traffic_records
                if record.timestamp >= today_start
            ]

            today_upload = sum(record.upload_bytes for record in today_records)
            today_download = sum(record.download_bytes for record in today_records)

            # 计算本周的活动
            week_start = datetime.now() - timedelta(days=7)
            week_logs = [
                log for log in self._activity_logs
                if log.timestamp >= week_start
            ]

            return {
                'total_activities': len(self._activity_logs),
                'week_activities': len(week_logs),
                'today_upload_mb': round(today_upload / (1024 * 1024), 2),
                'today_download_mb': round(today_download / (1024 * 1024), 2),
                'total_traffic': self.get_total_traffic()
            }


# 全局统计管理器实例
statistics_manager = StatisticsManager()
