import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime

class JSONHandler:
    def __init__(self, file_path: Path):
        self.file_path = file_path
        self._ensure_file()
    
    def _ensure_file(self):
        if not self.file_path.exists():
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            self.write([])
    
    def read(self) -> List[Dict[str, Any]]:
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def write(self, data: List[Dict[str, Any]]):
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    
    def add(self, item: Dict[str, Any]) -> Dict[str, Any]:
        data = self.read()
        item['id'] = self._generate_id(data)
        item['created_at'] = datetime.now().isoformat()
        item['updated_at'] = datetime.now().isoformat()
        data.append(item)
        self.write(data)
        return item
    
    def update(self, item_id: Any, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        data = self.read()
        for i, item in enumerate(data):
            if item.get('id') == item_id:
                updates['updated_at'] = datetime.now().isoformat()
                data[i].update(updates)
                self.write(data)
                return data[i]
        return None
    
    def delete(self, item_id: Any) -> bool:
        data = self.read()
        original_length = len(data)
        data = [item for item in data if item.get('id') != item_id]
        if len(data) != original_length:
            self.write(data)
            return True
        return False
    
    def get_by_id(self, item_id: Any) -> Optional[Dict[str, Any]]:
        data = self.read()
        for item in data:
            if item.get('id') == item_id:
                return item
        return None
    
    def filter(self, **kwargs) -> List[Dict[str, Any]]:
        data = self.read()
        result = []
        for item in data:
            match = True
            for key, value in kwargs.items():
                if item.get(key) != value:
                    match = False
                    break
            if match:
                result.append(item)
        return result
    
    def _generate_id(self, data: List[Dict[str, Any]]) -> int:
        if not data:
            return 1
        return max(item.get('id', 0) for item in data) + 1
