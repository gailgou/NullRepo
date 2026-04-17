from dataclasses import dataclass, field
from datetime import time, datetime
from typing import Optional
import uuid


@dataclass
class Task:
    name: str
    estimated_duration: float  # 小时
    priority: int  # 1-3, 3最高 (P0=3, P1=2, P2=1)，兼容旧数据1-5
    is_completed: bool = False
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at: datetime = field(default_factory=datetime.now)
    
    @staticmethod
    def _convert_priority(priority: int) -> int:
        if priority >= 5:
            return 3
        elif priority == 4:
            return 2
        else:
            return priority
    
    def __post_init__(self):
        if self.priority < 1 or self.priority > 5:
            raise ValueError("优先级必须在1-5之间")
        self.priority = self._convert_priority(self.priority)
        if self.estimated_duration <= 0:
            raise ValueError("预估时长必须大于0")
    
    def mark_completed(self):
        self.is_completed = True
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "estimated_duration": self.estimated_duration,
            "priority": self.priority,
            "is_completed": self.is_completed,
            "created_at": self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data["id"],
            name=data["name"],
            estimated_duration=data["estimated_duration"],
            priority=data["priority"],
            is_completed=data["is_completed"],
            created_at=datetime.fromisoformat(data["created_at"])
        )


@dataclass
class TimeBlock:
    start_time: time
    end_time: time
    task: Optional[Task] = None  # None表示休息
    is_rest: bool = False
    is_completed: bool = False
    
    @property
    def duration(self):
        """计算时间块时长（小时）"""
        start_minutes = self.start_time.hour * 60 + self.start_time.minute
        end_minutes = self.end_time.hour * 60 + self.end_time.minute
        return (end_minutes - start_minutes) / 60
    
    def __str__(self):
        time_str = f"{self.start_time.strftime('%H:%M')}-{self.end_time.strftime('%H:%M')}"
        if self.is_rest:
            return f"{time_str} 休息"
        elif self.task:
            status = "✓" if self.is_completed else ""
            return f"{time_str} {self.task.name} {status}"
        return time_str
    
    def to_dict(self):
        return {
            "start_time": self.start_time.strftime("%H:%M"),
            "end_time": self.end_time.strftime("%H:%M"),
            "task_id": self.task.id if self.task else None,
            "is_rest": self.is_rest,
            "is_completed": self.is_completed
        }
