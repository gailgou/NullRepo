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
        
        if not sorted_tasks:
            return self.schedule
        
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
        
        morning_free = morning_duration - morning_used
        afternoon_free = afternoon_duration - afternoon_used
        
        morning_blocks = self._generate_blocks_with_rest(
            morning_tasks, work_start, lunch_start, morning_free
        )
        afternoon_blocks = self._generate_blocks_with_rest(
            afternoon_tasks, lunch_end, work_end, afternoon_free
        )
        
        self.schedule = morning_blocks + afternoon_blocks
        
        return self.schedule
    
    def _generate_blocks_with_rest(
        self, 
        tasks: List[Task], 
        start_minutes: int, 
        end_minutes: int, 
        free_hours: float
    ) -> List[TimeBlock]:
        blocks: List[TimeBlock] = []
        
        if not tasks:
            return blocks
        
        total_free_minutes = free_hours * 60
        num_tasks = len(tasks)
        
        rest_distribution = []
        
        if num_tasks == 1:
            rest_distribution = [0.3, 0.7] if random.random() < 0.5 else [0.7, 0.3]
        else:
            num_gaps = num_tasks + 1
            weights = [random.random() for _ in range(num_gaps)]
            total_weight = sum(weights)
            rest_distribution = [w / total_weight for w in weights]
        
        rest_minutes_list = [int(r * total_free_minutes) for r in rest_distribution]
        
        diff = total_free_minutes - sum(rest_minutes_list)
        if diff > 0:
            rest_minutes_list[0] += int(diff)
        
        current_time = start_minutes
        
        for i, task in enumerate(tasks):
            if i < len(rest_minutes_list) and rest_minutes_list[i] > 0:
                rest_min = rest_minutes_list[i]
                
                while rest_min > 0:
                    block_rest = min(rest_min, self.MAX_REST_MINUTES)
                    if block_rest < 10 and i > 0:
                        break
                    
                    rest_end = current_time + block_rest
                    if rest_end > end_minutes:
                        rest_end = end_minutes
                        block_rest = rest_end - current_time
                    
                    if block_rest >= 10:
                        rest_block = TimeBlock(
                            start_time=self._minutes_to_time(current_time),
                            end_time=self._minutes_to_time(rest_end),
                            task=None,
                            is_rest=True
                        )
                        blocks.append(rest_block)
                    
                    current_time = rest_end
                    rest_min -= block_rest
            
            task_minutes = int(task.estimated_duration * 60)
            task_end = current_time + task_minutes
            
            if task_end > end_minutes:
                task_end = end_minutes
            
            task_block = TimeBlock(
                start_time=self._minutes_to_time(current_time),
                end_time=self._minutes_to_time(task_end),
                task=task,
                is_rest=False
            )
            blocks.append(task_block)
            
            current_time = task_end
        
        if len(tasks) < len(rest_minutes_list):
            rest_min = rest_minutes_list[len(tasks)]
            while rest_min > 0 and current_time < end_minutes:
                block_rest = min(rest_min, self.MAX_REST_MINUTES, end_minutes - current_time)
                if block_rest < 10:
                    break
                
                rest_end = current_time + block_rest
                rest_block = TimeBlock(
                    start_time=self._minutes_to_time(current_time),
                    end_time=self._minutes_to_time(rest_end),
                    task=None,
                    is_rest=True
                )
                blocks.append(rest_block)
                
                current_time = rest_end
                rest_min -= block_rest
        
        return blocks
    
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
