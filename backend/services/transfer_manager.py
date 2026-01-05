"""
Transfer Manager
传输管理模块
"""

import uuid
from typing import Dict, Optional, Callable
from dataclasses import dataclass, asdict
from datetime import datetime
from threading import Lock


@dataclass
class TransferTask:
    """传输任务数据类"""
    id: str
    filename: str
    type: str  # 'upload' or 'download'
    status: str  # 'pending', 'active', 'completed', 'error', 'cancelled', 'interrupted'
    total_bytes: int
    transferred_bytes: int
    offset: int = 0  # 断点续传的偏移量
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    error_message: Optional[str] = None

    @property
    def progress_percent(self) -> float:
        """计算进度百分比"""
        if self.total_bytes == 0:
            return 0.0
        return (self.transferred_bytes / self.total_bytes) * 100

    @property
    def speed(self) -> float:
        """计算传输速度(字节/秒)"""
        if not self.start_time:
            return 0.0

        elapsed = (datetime.now() - self.start_time).total_seconds()
        if elapsed == 0:
            return 0.0

        return self.transferred_bytes / elapsed

    @property
    def estimated_time(self) -> float:
        """估计剩余时间(秒)"""
        speed = self.speed
        if speed == 0:
            return 0.0

        remaining_bytes = self.total_bytes - self.transferred_bytes
        return remaining_bytes / speed

    def to_dict(self) -> dict:
        """转换为字典"""
        data = asdict(self)
        data['progress_percent'] = self.progress_percent
        data['speed'] = self.speed
        data['estimated_time'] = self.estimated_time
        if self.start_time:
            data['start_time'] = self.start_time.isoformat()
        if self.end_time:
            data['end_time'] = self.end_time.isoformat()
        return data


class TransferManager:
    """传输管理器,管理文件传输任务"""

    def __init__(self):
        """初始化传输管理器"""
        self._tasks: Dict[str, TransferTask] = {}
        self._lock = Lock()
        self._callbacks: Dict[str, list] = {}  # 传输ID -> 回调函数列表

    def create_transfer(self, filename: str, transfer_type: str, total_bytes: int, offset: int = 0) -> str:
        """
        创建传输任务

        Args:
            filename: 文件名
            transfer_type: 传输类型 'upload' or 'download'
            total_bytes: 文件总大小
            offset: 断点续传的偏移量（已传输的字节数）

        Returns:
            str: 传输任务ID
        """
        with self._lock:
            task_id = str(uuid.uuid4())
            task = TransferTask(
                id=task_id,
                filename=filename,
                type=transfer_type,
                status='pending',
                total_bytes=total_bytes,
                transferred_bytes=offset,  # 初始值为偏移量
                offset=offset
            )
            self._tasks[task_id] = task
            self._callbacks[task_id] = []
            return task_id

    def start_transfer(self, transfer_id: str):
        """开始传输"""
        with self._lock:
            if transfer_id in self._tasks:
                task = self._tasks[transfer_id]
                task.status = 'active'
                task.start_time = datetime.now()

    def update_progress(self, transfer_id: str, transferred_bytes: int):
        """
        更新传输进度

        Args:
            transfer_id: 传输ID
            transferred_bytes: 已传输字节数
        """
        with self._lock:
            if transfer_id in self._tasks:
                task = self._tasks[transfer_id]
                task.transferred_bytes = transferred_bytes

                # 触发回调
                self._trigger_callbacks(transfer_id)

    def complete_transfer(self, transfer_id: str, success: bool = True, error_message: str = None):
        """
        完成传输

        Args:
            transfer_id: 传输ID
            success: 是否成功
            error_message: 错误消息
        """
        with self._lock:
            if transfer_id in self._tasks:
                task = self._tasks[transfer_id]
                task.status = 'completed' if success else 'error'
                task.end_time = datetime.now()
                if error_message:
                    task.error_message = error_message

                # 触发回调
                self._trigger_callbacks(transfer_id)

                # 发送传输完成事件
                self._emit_completion_event(transfer_id, success, error_message)

    def _emit_completion_event(self, transfer_id: str, success: bool, error_message: str = None):
        """发送传输完成事件"""
        try:
            from websocket.events import emit_transfer_complete, emit_transfer_error
            task = self._tasks[transfer_id]
            
            if success:
                emit_transfer_complete(transfer_id, task.to_dict())
            else:
                emit_transfer_error(transfer_id, {
                    'id': transfer_id,
                    'error': error_message or 'Unknown error',
                    **task.to_dict()
                })
        except ImportError:
            pass  # 如果WebSocket模块不可用，则忽略
        except Exception as e:
            pass  # 忽略WebSocket发送错误

    def cancel_transfer(self, transfer_id: str):
        """取消传输"""
        with self._lock:
            if transfer_id in self._tasks:
                task = self._tasks[transfer_id]
                task.status = 'cancelled'
                task.end_time = datetime.now()

    def get_transfer(self, transfer_id: str) -> Optional[TransferTask]:
        """获取传输任务"""
        with self._lock:
            return self._tasks.get(transfer_id)

    def get_transfer_dict(self, transfer_id: str) -> Optional[dict]:
        """获取传输任务字典"""
        task = self.get_transfer(transfer_id)
        return task.to_dict() if task else None

    def get_all_transfers(self) -> list:
        """获取所有传输任务"""
        with self._lock:
            return [task.to_dict() for task in self._tasks.values()]

    def remove_transfer(self, transfer_id: str):
        """移除传输任务"""
        with self._lock:
            if transfer_id in self._tasks:
                del self._tasks[transfer_id]
            if transfer_id in self._callbacks:
                del self._callbacks[transfer_id]

    def add_callback(self, transfer_id: str, callback: Callable):
        """添加进度回调函数"""
        with self._lock:
            if transfer_id in self._callbacks:
                self._callbacks[transfer_id].append(callback)

    def _trigger_callbacks(self, transfer_id: str):
        """触发回调函数"""
        if transfer_id in self._callbacks:
            task = self._tasks[transfer_id]
            for callback in self._callbacks[transfer_id]:
                try:
                    callback(task.to_dict())
                except Exception:
                    pass  # 忽略回调函数中的异常

        # 导入WebSocket事件并发送进度更新
        try:
            from websocket.events import emit_transfer_progress
            task = self._tasks[transfer_id]
            if task.status == 'active':
                emit_transfer_progress(transfer_id, task.to_dict())
        except ImportError:
            pass  # 如果WebSocket模块不可用，则忽略
        except Exception as e:
            pass  # 忽略WebSocket发送错误

    def create_progress_callback(self, transfer_id: str) -> Callable:
        """
        创建进度回调函数

        Returns:
            Callable: 可用于FTPClient的回调函数
        """
        def callback(transferred: int, total: int):
            self.update_progress(transfer_id, transferred)

        return callback
