from datetime import time, timedelta
from typing import List, Dict, Optional
import random
from models import Task, TimeBlock
from task_manager import TaskManager


class Scheduler:
    WORK_START = time(9, 0)
    LUNCH_START = time(12, 0)
    LUNCH_END = time(13, 0)
    WORK_END = time(18, 0)
    MAX_WORK_HOURS = 8.0
    MAX_REST_MINUTES = 30
    
    def __init__(self, task_manager: TaskManager):
        self.task_manager = task_manager
        self.schedule: List[TimeBlock] = []
    
    @staticmethod
    def _time_to_minutes(t: time) -> int:
        return t.hour * 60 + t.minute
    
    @staticmethod
    def _minutes_to_time(minutes: int) -> time:
        hours = minutes // 60
        mins = minutes % 60
        return time(hours, mins)
    
    def _is_lunch_time(self, minutes: int) -> bool:
        lunch_start = self._time_to_minutes(self.LUNCH_START)
        lunch_end = self._time_to_minutes(self.LUNCH_END)
        return lunch_start <= minutes < lunch_end
    
    def _is_work_time(self, minutes: int) -> bool:
        work_start = self._time_to_minutes(self.WORK_START)
        lunch_start = self._time_to_minutes(self.LUNCH_START)
        lunch_end = self._time_to_minutes(self.LUNCH_END)
        work_end = self._time_to_minutes(self.WORK_END)
        
        return (work_start <= minutes < lunch_start) or (lunch_end <= minutes < work_end)
    
    def generate_schedule(self) -> List[TimeBlock]:
        self.schedule = []
        
        sorted_tasks = self.task_manager.get_sorted_tasks()
        
        total_task_duration = self.task_manager.get_total_duration()
        
        work_start = self._time_to_minutes(self.WORK_START)
        lunch_start = self._time_to_minutes(self.LUNCH_START)
        lunch_end = self._time_to_minutes(self.LUNCH_END)
        work_end = self._time_to_minutes(self.WORK_END)
        
        morning_duration = (lunch_start - work_start) / 60.0
        afternoon_duration = (work_end - lunch_end) / 60.0
        
        morning_tasks: List[Task] = []
        afternoon_tasks: List[Task] = []
        
        morning_used = 0.0
        afternoon_used = 0.0
        
        for task in sorted_tasks:
            task_duration = task.estimated_duration
            
            if morning_used + task_duration <= morning_duration:
                morning_tasks.append(task)
                morning_used += task_duration
            elif afternoon_used + task_duration <= afternoon_duration:
                afternoon_tasks.append(task)
                afternoon_used += task_duration
        
        current_time = work_start
        
        for task in morning_tasks:
            if self._is_lunch_time(current_time):
                current_time = lunch_end
            
            task_minutes = int(task.estimated_duration * 60)
            block_end = current_time + task_minutes
            
            if block_end > lunch_start:
                block_end = lunch_start
            
            time_block = TimeBlock(
                start_time=self._minutes_to_time(current_time),
                end_time=self._minutes_to_time(block_end),
                task=task,
                is_rest=False
            )
            self.schedule.append(time_block)
            
            current_time = block_end
        
        morning_free = (lunch_start - current_time) / 60.0
        if morning_free > 0:
            self._add_rest_blocks(current_time, lunch_start, morning_free)
        
        current_time = lunch_end
        
        for task in afternoon_tasks:
            task_minutes = int(task.estimated_duration * 60)
            block_end = current_time + task_minutes
            
            if block_end > work_end:
                block_end = work_end
            
            time_block = TimeBlock(
                start_time=self._minutes_to_time(current_time),
                end_time=self._minutes_to_time(block_end),
                task=task,
                is_rest=False
            )
            self.schedule.append(time_block)
            
            current_time = block_end
        
        afternoon_free = (work_end - current_time) / 60.0
        if afternoon_free > 0:
            self._add_rest_blocks(current_time, work_end, afternoon_free)
        
        return self.schedule
    
    def _add_rest_blocks(self, start_minutes: int, end_minutes: int, total_free_hours: float):
        total_free_minutes = total_free_hours * 60
        
        if total_free_minutes <= 0:
            return
        
        current = start_minutes
        
        while current < end_minutes:
            remaining = end_minutes - current
            
            if remaining <= 0:
                break
            
            if remaining >= 30:
                rest_minutes = random.randint(20, 30)
            elif remaining >= 15:
                rest_minutes = random.randint(15, int(remaining))
            else:
                rest_minutes = int(remaining)
            
            rest_end = current + rest_minutes
            if rest_end > end_minutes:
                rest_end = end_minutes
            
            rest_block = TimeBlock(
                start_time=self._minutes_to_time(current),
                end_time=self._minutes_to_time(rest_end),
                task=None,
                is_rest=True
            )
            self.schedule.append(rest_block)
            
            current = rest_end
    
    def get_schedule(self) -> List[TimeBlock]:
        if not self.schedule:
            self.generate_schedule()
        return self.schedule
    
    def get_work_blocks(self) -> List[TimeBlock]:
        return [block for block in self.get_schedule() if not block.is_rest]
    
    def get_rest_blocks(self) -> List[TimeBlock]:
        return [block for block in self.get_schedule() if block.is_rest]
    
    def get_total_work_time(self) -> float:
        return sum(block.duration for block in self.get_work_blocks())
    
    def get_total_rest_time(self) -> float:
        return sum(block.duration for block in self.get_rest_blocks())
    
    def mark_block_completed(self, block_index: int) -> bool:
        if 0 <= block_index < len(self.schedule):
            block = self.schedule[block_index]
            if not block.is_rest and block.task:
                block.is_completed = True
                self.task_manager.mark_task_completed(block.task.id)
                return True
        return False
    
    def get_completed_work_time(self) -> float:
        return sum(
            block.duration 
            for block in self.get_schedule() 
            if not block.is_rest and block.is_completed
        )
