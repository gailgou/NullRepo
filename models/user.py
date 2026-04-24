from typing import Optional, Dict, Any, List
from utils.json_handler import JSONHandler
from config import USERS_FILE
import hashlib

class UserRole:
    MERCHANT = "merchant"
    CUSTOMER = "customer"

class User:
    def __init__(self):
        self.handler = JSONHandler(USERS_FILE)
    
    def create_user(self, username: str, password: str, role: str, 
                     name: str = "", phone: str = "") -> Dict[str, Any]:
        existing = self.handler.filter(username=username)
        if existing:
            raise ValueError(f"用户名 '{username}' 已存在")
        
        password_hash = self._hash_password(password)
        user_data = {
            'username': username,
            'password_hash': password_hash,
            'role': role,
            'name': name,
            'phone': phone,
            'active': True
        }
        return self.handler.add(user_data)
    
    def authenticate(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        users = self.handler.filter(username=username)
        if not users:
            return None
        
        user = users[0]
        password_hash = self._hash_password(password)
        
        if user.get('password_hash') == password_hash and user.get('active', True):
            return {k: v for k, v in user.items() if k != 'password_hash'}
        return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        user = self.handler.get_by_id(user_id)
        if user:
            return {k: v for k, v in user.items() if k != 'password_hash'}
        return None
    
    def get_all_merchants(self) -> List[Dict[str, Any]]:
        merchants = self.handler.filter(role=UserRole.MERCHANT)
        return [{k: v for k, v in u.items() if k != 'password_hash'} for u in merchants]
    
    def update_user(self, user_id: int, **updates) -> Optional[Dict[str, Any]]:
        if 'password' in updates:
            updates['password_hash'] = self._hash_password(updates.pop('password'))
        if 'password_hash' in updates:
            del updates['password_hash']
        return self.handler.update(user_id, updates)
    
    def _hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_default_merchant(self):
        merchants = self.get_all_merchants()
        if not merchants:
            self.create_user(
                username="admin",
                password="123456",
                role=UserRole.MERCHANT,
                name="管理员",
                phone="13800138000"
            )
            print("已创建默认商家账号: admin / 123456")
