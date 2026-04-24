import os
import base64
import hashlib
import json
from typing import Optional, Tuple, Dict, Any
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag


class CryptoManager:
    """加密管理器 - 处理库级加密和单条日记加密"""
    
    def __init__(self, data_dir: str):
        """
        初始化加密管理器
        
        Args:
            data_dir: 数据目录路径
        """
        self.data_dir = data_dir
        self.salt_file = os.path.join(data_dir, '.salt')
        self.master_key: Optional[bytes] = None
        self._iterations = 100000
        self._salt_size = 16
        self._nonce_size = 12
        self._tag_size = 16
    
    def _generate_salt(self) -> bytes:
        """生成随机盐值"""
        return os.urandom(self._salt_size)
    
    def _generate_nonce(self) -> bytes:
        """生成随机nonce"""
        return os.urandom(self._nonce_size)
    
    def _derive_key(self, password: str, salt: bytes) -> bytes:
        """
        从密码派生密钥
        
        Args:
            password: 用户密码
            salt: 盐值
            
        Returns:
            派生的32字节密钥（AES-256）
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=self._iterations,
        )
        return kdf.derive(password.encode('utf-8'))
    
    def _hash_password(self, password: str, salt: bytes) -> bytes:
        """
        哈希密码用于验证
        
        Args:
            password: 密码
            salt: 盐值
            
        Returns:
            哈希值
        """
        return hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt,
            self._iterations
        )
    
    def setup_master_password(self, password: str) -> bool:
        """
        设置主密码（首次运行时）
        
        Args:
            password: 用户选择的密码
            
        Returns:
            是否成功
        """
        try:
            if not os.path.exists(self.data_dir):
                os.makedirs(self.data_dir)
            
            salt = self._generate_salt()
            password_hash = self._hash_password(password, salt)
            
            salt_data = {
                'salt': base64.b64encode(salt).decode('utf-8'),
                'password_hash': base64.b64encode(password_hash).decode('utf-8'),
                'iterations': self._iterations
            }
            
            with open(self.salt_file, 'w', encoding='utf-8') as f:
                json.dump(salt_data, f)
            
            self.master_key = self._derive_key(password, salt)
            
            return True
            
        except Exception as e:
            print(f"设置主密码失败: {e}")
            return False
    
    def verify_master_password(self, password: str) -> bool:
        """
        验证主密码
        
        Args:
            password: 用户输入的密码
            
        Returns:
            密码是否正确
        """
        try:
            if not os.path.exists(self.salt_file):
                return False
            
            with open(self.salt_file, 'r', encoding='utf-8') as f:
                salt_data = json.load(f)
            
            salt = base64.b64decode(salt_data['salt'])
            stored_hash = base64.b64decode(salt_data['password_hash'])
            
            computed_hash = self._hash_password(password, salt)
            
            if computed_hash == stored_hash:
                self.master_key = self._derive_key(password, salt)
                return True
            
            return False
            
        except Exception as e:
            print(f"验证密码失败: {e}")
            return False
    
    def is_db_encrypted(self) -> bool:
        """
        检查数据库是否已加密（即是否已设置主密码）
        
        Returns:
            是否已设置主密码
        """
        return os.path.exists(self.salt_file)
    
    def change_master_password(self, old_password: str, new_password: str) -> bool:
        """
        更改主密码
        
        Args:
            old_password: 旧密码
            new_password: 新密码
            
        Returns:
            是否成功
        """
        if not self.verify_master_password(old_password):
            return False
        
        try:
            with open(self.salt_file, 'r', encoding='utf-8') as f:
                salt_data = json.load(f)
            
            salt = self._generate_salt()
            password_hash = self._hash_password(new_password, salt)
            
            salt_data['salt'] = base64.b64encode(salt).decode('utf-8')
            salt_data['password_hash'] = base64.b64encode(password_hash).decode('utf-8')
            
            with open(self.salt_file, 'w', encoding='utf-8') as f:
                json.dump(salt_data, f)
            
            self.master_key = self._derive_key(new_password, salt)
            
            return True
            
        except Exception as e:
            print(f"更改密码失败: {e}")
            return False
    
    # ==================== 单条日记加密 ====================
    
    def encrypt_diary(self, title: str, content: str, 
                      custom_password: Optional[str] = None) -> Tuple[bytes, bytes, bytes]:
        """
        加密单条日记
        
        Args:
            title: 日记标题
            content: 日记内容
            custom_password: 可选的自定义密码（二次加密专用密码）
            
        Returns:
            (加密数据, nonce, tag)
        """
        diary_data = {
            'title': title,
            'content': content,
            'timestamp': os.urandom(8).hex()
        }
        
        plaintext = json.dumps(diary_data, ensure_ascii=False).encode('utf-8')
        
        if custom_password:
            salt = self._generate_salt()
            key = self._derive_key(custom_password, salt)
            plaintext = salt + plaintext
        else:
            if self.master_key is None:
                raise ValueError("主密钥未初始化，请先验证密码")
            key = self.master_key
        
        aesgcm = AESGCM(key)
        nonce = self._generate_nonce()
        
        ciphertext = aesgcm.encrypt(nonce, plaintext, None)
        
        tag = ciphertext[-self._tag_size:]
        encrypted_data = ciphertext[:-self._tag_size]
        
        return encrypted_data, nonce, tag
    
    def decrypt_diary(self, encrypted_data: bytes, nonce: bytes, tag: bytes,
                      custom_password: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        解密单条日记
        
        Args:
            encrypted_data: 加密数据
            nonce: nonce
            tag: 认证标签
            custom_password: 可选的自定义密码（用于二次加密的日记）
            
        Returns:
            解密后的日记数据字典，失败返回None
        """
        if custom_password:
            return self.decrypt_single_diary_with_password(encrypted_data, nonce, tag, custom_password)
        
        if self.master_key is None:
            raise ValueError("主密钥未初始化，请先验证密码")
        
        ciphertext = encrypted_data + tag
        
        try:
            aesgcm = AESGCM(self.master_key)
            plaintext = aesgcm.decrypt(nonce, ciphertext, None)
            
            if len(plaintext) >= self._salt_size:
                try:
                    diary_data = json.loads(plaintext.decode('utf-8'))
                    return diary_data
                except (json.JSONDecodeError, UnicodeDecodeError):
                    pass
            
            diary_data = json.loads(plaintext.decode('utf-8'))
            return diary_data
            
        except (InvalidTag, json.JSONDecodeError, UnicodeDecodeError):
            return None
    
    def encrypt_single_diary_with_password(self, title: str, content: str, 
                                            password: str) -> Tuple[bytes, bytes, bytes]:
        """
        使用自定义密码加密单条日记（二次加密）
        
        Args:
            title: 日记标题
            content: 日记内容
            password: 自定义密码
            
        Returns:
            (加密数据, nonce, tag)
        """
        salt = self._generate_salt()
        key = self._derive_key(password, salt)
        
        diary_data = {
            'title': title,
            'content': content,
            'timestamp': os.urandom(8).hex()
        }
        
        plaintext = json.dumps(diary_data, ensure_ascii=False).encode('utf-8')
        
        aesgcm = AESGCM(key)
        nonce = self._generate_nonce()
        
        ciphertext = aesgcm.encrypt(nonce, plaintext, None)
        
        tag = ciphertext[-self._tag_size:]
        actual_encrypted = ciphertext[:-self._tag_size]
        
        encrypted_data = salt + actual_encrypted
        
        return encrypted_data, nonce, tag
    
    def decrypt_single_diary_with_password(self, encrypted_data: bytes, nonce: bytes, 
                                             tag: bytes, password: str) -> Optional[Dict[str, Any]]:
        """
        使用自定义密码解密单条日记（二次加密）
        
        Args:
            encrypted_data: 加密数据（包含salt在开头）
            nonce: nonce
            tag: 认证标签
            password: 自定义密码
            
        Returns:
            解密后的日记数据字典，失败返回None
        """
        try:
            if len(encrypted_data) < self._salt_size:
                return None
            
            salt = encrypted_data[:self._salt_size]
            actual_encrypted = encrypted_data[self._salt_size:]
            
            ciphertext = actual_encrypted + tag
            
            key = self._derive_key(password, salt)
            aesgcm = AESGCM(key)
            
            plaintext = aesgcm.decrypt(nonce, ciphertext, None)
            
            diary_data = json.loads(plaintext.decode('utf-8'))
            return diary_data
            
        except (InvalidTag, json.JSONDecodeError, UnicodeDecodeError, Exception):
            return None
    
    def verify_diary_password(self, encrypted_data: bytes, nonce: bytes, 
                             tag: bytes, password: str) -> bool:
        """
        验证单条日记的自定义密码
        
        Args:
            encrypted_data: 加密数据
            nonce: nonce
            tag: 认证标签
            password: 待验证的密码
            
        Returns:
            密码是否正确
        """
        result = self.decrypt_single_diary_with_password(encrypted_data, nonce, tag, password)
        return result is not None
