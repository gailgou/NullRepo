import json
from typing import List, Dict, Optional
from datetime import datetime
from utils.encryption import EncryptionManager


class RecordManager:
    def __init__(self, encryption_manager: EncryptionManager):
        self.encryption_manager = encryption_manager
        self.records: List[Dict] = []
    
    def load_records(self, encrypted_data: bytes):
        try:
            decrypted_data = self.encryption_manager.decrypt(encrypted_data)
            self.records = json.loads(decrypted_data)
        except Exception:
            self.records = []
    
    def save_records(self) -> bytes:
        json_data = json.dumps(self.records, ensure_ascii=False)
        return self.encryption_manager.encrypt(json_data)
    
    def add_record(self, platform: str, account: str, password: str, 
                   notes: str = "") -> int:
        record = {
            "id": self._generate_id(),
            "platform": platform,
            "account": account,
            "password": password,
            "notes": notes,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        self.records.append(record)
        return record["id"]
    
    def get_record(self, record_id: int) -> Optional[Dict]:
        for record in self.records:
            if record["id"] == record_id:
                return record
        return None
    
    def update_record(self, record_id: int, platform: str = None, 
                      account: str = None, password: str = None, 
                      notes: str = None) -> bool:
        record = self.get_record(record_id)
        if not record:
            return False
        
        if platform is not None:
            record["platform"] = platform
        if account is not None:
            record["account"] = account
        if password is not None:
            record["password"] = password
        if notes is not None:
            record["notes"] = notes
        
        record["updated_at"] = datetime.now().isoformat()
        return True
    
    def delete_record(self, record_id: int) -> bool:
        for i, record in enumerate(self.records):
            if record["id"] == record_id:
                del self.records[i]
                return True
        return False
    
    def search_records(self, keyword: str = "", platform: str = "") -> List[Dict]:
        results = self.records.copy()
        
        if platform:
            results = [r for r in results if platform.lower() in r["platform"].lower()]
        
        if keyword:
            keyword_lower = keyword.lower()
            results = [r for r in results if 
                      keyword_lower in r["platform"].lower() or
                      keyword_lower in r["account"].lower()]
        
        results.sort(key=lambda x: x["updated_at"], reverse=True)
        return results
    
    def get_all_records(self) -> List[Dict]:
        return sorted(self.records, key=lambda x: x["updated_at"], reverse=True)
    
    def _generate_id(self) -> int:
        if not self.records:
            return 1
        return max(record["id"] for record in self.records) + 1
