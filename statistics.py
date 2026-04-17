from dataclasses import dataclass
from typing import List
from models import Task
from scheduler import Scheduler


@dataclass
class DailyStatistics:
    total_tasks: int = 0
    completed_tasks: int = 0
    total_duration: float = 0.0  # 小时
    completed_duration: float = 0.0  # 小时
    work_saturation: float = 0.0  # 工作时间 / 8小时
    completion_rate: float = 0.0  # 完成率
    rest_time: float = 0.0  # 休息时间（小时）


class Statistics:
    MAX_WORK_HOURS = 8.0
    
    def __init__(self, scheduler: Scheduler):
        self.scheduler = scheduler
    
    def calculate(self) -> DailyStatistics:
        task_manager = self.scheduler.task_manager
        
        total_tasks = len(task_manager.get_all_tasks())
        completed_tasks = len(task_manager.get_completed_tasks())
        
        total_duration = task_manager.get_total_duration()
        completed_duration = task_manager.get_completed_duration()
        
        schedule = self.scheduler.get_schedule()
        
        work_blocks = [b for b in schedule if not b.is_rest]
        total_work_time = sum(b.duration for b in work_blocks)
        completed_work_time = sum(b.duration for b in work_blocks if b.is_completed)
        
        rest_blocks = [b for b in schedule if b.is_rest]
        rest_time = sum(b.duration for b in rest_blocks)
        
        work_saturation = total_work_time / self.MAX_WORK_HOURS if self.MAX_WORK_HOURS > 0 else 0.0
        
        if total_tasks > 0:
            completion_rate = completed_tasks / total_tasks
        elif total_duration > 0:
            completion_rate = completed_duration / total_duration
        else:
            completion_rate = 0.0
        
        work_saturation = max(0.0, min(1.0, work_saturation))
        completion_rate = max(0.0, min(1.0, completion_rate))
        
        return DailyStatistics(
            total_tasks=total_tasks,
            completed_tasks=completed_tasks,
            total_duration=total_duration,
            completed_duration=completed_duration,
            work_saturation=work_saturation,
            completion_rate=completion_rate,
            rest_time=rest_time
        )
    
    def get_summary(self) -> str:
        stats = self.calculate()
        
        lines = [
            "=" * 40,
            "今日统计",
            "=" * 40,
            f"任务总数: {stats.total_tasks} 个",
            f"已完成: {stats.completed_tasks} 个",
            f"总时长: {stats.total_duration:.1f} 小时",
            f"已完成时长: {stats.completed_duration:.1f} 小时",
            f"工作饱和度: {stats.work_saturation * 100:.1f}%",
            f"完成率: {stats.completion_rate * 100:.1f}%",
            f"休息时间: {stats.rest_time:.1f} 小时",
            "=" * 40,
        ]
        
        return "\n".join(lines)
    
    def get_formatted_stats(self) -> dict:
        stats = self.calculate()
        return {
            "total_tasks": stats.total_tasks,
            "completed_tasks": stats.completed_tasks,
            "total_duration": f"{stats.total_duration:.1f}小时",
            "completed_duration": f"{stats.completed_duration:.1f}小时",
            "work_saturation": f"{stats.work_saturation * 100:.1f}%",
            "completion_rate": f"{stats.completion_rate * 100:.1f}%",
            "rest_time": f"{stats.rest_time:.1f}小时"
        }
