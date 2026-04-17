import json
import os
from datetime import datetime
from typing import List, Optional, Dict
from models import Task


class TaskManager:
    def __init__(self, data_file: str = "tasks.json"):
        self.data_file = data_file
        self.tasks: List[Task] = []
        self._load_tasks()
    
    def _load_tasks(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    today = datetime.now().date()
                    
                    for task_data in data:
                        created_at = datetime.fromisoformat(task_data["created_at"])
                        if created_at.date() == today:
                            task = Task.from_dict(task_data)
                            self.tasks.append(task)
            except (json.JSONDecodeError, KeyError):
                self.tasks = []
    
    def _save_tasks(self):
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump([task.to_dict() for task in self.tasks], f, ensure_ascii=False, indent=2)
    
    def add_task(self, name: str, estimated_duration: float, priority: int) -> Task:
        task = Task(name=name, estimated_duration=estimated_duration, priority=priority)
        self.tasks.append(task)
        self._save_tasks()
        return task
    
    def remove_task(self, task_id: str) -> bool:
        for i, task in enumerate(self.tasks):
            if task.id == task_id:
                self.tasks.pop(i)
                self._save_tasks()
                return True
        return False
    
    def get_task(self, task_id: str) -> Optional[Task]:
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None
    
    def get_all_tasks(self) -> List[Task]:
        return self.tasks.copy()
    
    def get_sorted_tasks(self) -> List[Task]:
        return sorted(self.tasks, key=lambda t: (-t.priority, t.created_at))
    
    def mark_task_completed(self, task_id: str) -> bool:
        task = self.get_task(task_id)
        if task:
            task.mark_completed()
            self._save_tasks()
            return True
        return False
    
    def get_total_duration(self) -> float:
        return sum(task.estimated_duration for task in self.tasks)
    
    def get_completed_tasks(self) -> List[Task]:
        return [task for task in self.tasks if task.is_completed]
    
    def get_completed_duration(self) -> float:
        return sum(task.estimated_duration for task in self.tasks if task.is_completed)
    
    def clear_today_tasks(self):
        self.tasks = []
        self._save_tasks()
