import json
import os
import base64
from typing import List, Dict, Optional
from datetime import datetime, timedelta


class StorageManager:
    def __init__(self, data_dir: str = None):
        if data_dir is None:
            data_dir = os.path.join(os.path.expanduser("~"), ".password_manager")
        self.data_dir = data_dir
        self.config_file = os.path.join(data_dir, "config.json")
        self.records_file = os.path.join(data_dir, "records.enc")
        
        self._ensure_data_dir()
    
    def _ensure_data_dir(self):
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def is_first_run(self) -> bool:
        if not os.path.exists(self.config_file):
            return True
        
        config = self.load_config()
        if not config or not config.get("master_password_hash") or not config.get("salt"):
            return True
        
        return False
    
    def save_master_password(self, password_hash: bytes, salt: bytes, hint: str = ""):
        config = {
            "master_password_hash": base64.b64encode(password_hash).decode('utf-8'),
            "salt": base64.b64encode(salt).decode('utf-8'),
            "hint": hint,
            "failed_attempts": 0,
            "lock_until": None
        }
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f)
    
    def load_config(self) -> Dict:
        if not os.path.exists(self.config_file):
            return {}
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            if not isinstance(config, dict):
                return {}
            
            if config.get("master_password_hash"):
                try:
                    config["master_password_hash"] = base64.b64decode(config["master_password_hash"])
                except Exception:
                    return {}
            if config.get("salt"):
                try:
                    config["salt"] = base64.b64decode(config["salt"])
                except Exception:
                    return {}
            
            return config
        except json.JSONDecodeError:
            return {}
        except Exception:
            return {}
    
    def get_hint(self) -> str:
        config = self.load_config()
        return config.get("hint", "")
    
    def check_lock_status(self) -> tuple:
        config = self.load_config()
        if not config:
            return False, 0, 0
        
        failed_attempts = config.get("failed_attempts", 0)
        lock_until = config.get("lock_until")
        
        if lock_until:
            lock_datetime = datetime.fromisoformat(lock_until)
            now = datetime.now()
            if now < lock_datetime:
                remaining = (lock_datetime - now).total_seconds()
                return True, failed_attempts, remaining
            else:
                self._reset_failed_attempts()
                return False, 0, 0
        
        return False, failed_attempts, 0
    
    def increment_failed_attempts(self):
        if not os.path.exists(self.config_file):
            return
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            if not isinstance(config, dict):
                return
            
            failed_attempts = config.get("failed_attempts", 0) + 1
            config["failed_attempts"] = failed_attempts
            
            if failed_attempts >= 5:
                lock_duration = timedelta(minutes=5)
                config["lock_until"] = (datetime.now() + lock_duration).isoformat()
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f)
            
            return failed_attempts
        except Exception:
            return
    
    def _reset_failed_attempts(self):
        if not os.path.exists(self.config_file):
            return
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            if not isinstance(config, dict):
                return
            
            config["failed_attempts"] = 0
            config["lock_until"] = None
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f)
        except Exception:
            pass
    
    def unlock_on_success(self):
        self._reset_failed_attempts()
    
    def save_records(self, encrypted_records: bytes):
        with open(self.records_file, 'wb') as f:
            f.write(encrypted_records)
    
    def load_records(self) -> Optional[bytes]:
        if not os.path.exists(self.records_file):
            return None
        
        with open(self.records_file, 'rb') as f:
            return f.read()
