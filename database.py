import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional, Any, Tuple
from contextlib import contextmanager


def init_database(db_path: str) -> None:
    """
    初始化数据库，创建所有必要的表
    
    Args:
        db_path: 数据库文件路径
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 创建日记表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS diaries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL DEFAULT '',
            content TEXT NOT NULL DEFAULT '',
            diary_date DATE NOT NULL,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            is_encrypted INTEGER NOT NULL DEFAULT 0,
            encrypted_data BLOB,
            nonce BLOB,
            tag BLOB
        )
    ''')
    
    # 创建标签表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            color TEXT DEFAULT '#007AFF',
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建日记-标签关联表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS diary_tags (
            diary_id INTEGER NOT NULL,
            tag_id INTEGER NOT NULL,
            PRIMARY KEY (diary_id, tag_id),
            FOREIGN KEY (diary_id) REFERENCES diaries (id) ON DELETE CASCADE,
            FOREIGN KEY (tag_id) REFERENCES tags (id) ON DELETE CASCADE
        )
    ''')
    
    # 创建图片表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            diary_id INTEGER NOT NULL,
            file_path TEXT NOT NULL,
            file_name TEXT NOT NULL,
            file_size INTEGER NOT NULL,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (diary_id) REFERENCES diaries (id) ON DELETE CASCADE
        )
    ''')
    
    # 创建配置表（用于存储加密盐等）
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS config (
            key TEXT PRIMARY KEY,
            value TEXT,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建索引以提高查询性能
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_diaries_date ON diaries(diary_date)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_diaries_created ON diaries(created_at)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_tags_name ON tags(name)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_diary_tags_diary ON diary_tags(diary_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_diary_tags_tag ON diary_tags(tag_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_images_diary ON images(diary_id)')
    
    conn.commit()
    conn.close()


class Database:
    """数据库操作类"""
    
    def __init__(self, db_path: str):
        """
        初始化数据库连接
        
        Args:
            db_path: 数据库文件路径
        """
        self.db_path = db_path
        self._connect()
    
    def _connect(self) -> None:
        """建立数据库连接"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.execute('PRAGMA journal_mode=WAL')
        self.conn.execute('PRAGMA synchronous=NORMAL')
        self.conn.execute('PRAGMA foreign_keys=ON')
        self.conn.row_factory = sqlite3.Row
    
    def close(self) -> None:
        """关闭数据库连接"""
        if hasattr(self, 'conn') and self.conn:
            self.conn.close()
    
    @contextmanager
    def cursor(self):
        """获取游标上下文管理器"""
        cursor = self.conn.cursor()
        try:
            yield cursor
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise
        finally:
            cursor.close()
    
    # ==================== 日记操作 ====================
    
    def create_diary(self, title: str, content: str, diary_date: str, 
                     is_encrypted: bool = False, encrypted_data: Optional[bytes] = None,
                     nonce: Optional[bytes] = None, tag: Optional[bytes] = None) -> int:
        """
        创建新日记
        
        Args:
            title: 日记标题
            content: 日记内容
            diary_date: 日记日期（YYYY-MM-DD格式）
            is_encrypted: 是否加密
            encrypted_data: 加密后的数据（如果加密）
            nonce: 加密使用的nonce
            tag: 加密标签
            
        Returns:
            新日记的ID
        """
        with self.cursor() as cur:
            if is_encrypted and encrypted_data:
                cur.execute('''
                    INSERT INTO diaries (title, content, diary_date, is_encrypted, encrypted_data, nonce, tag)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', ('', '', diary_date, 1, encrypted_data, nonce, tag))
            else:
                cur.execute('''
                    INSERT INTO diaries (title, content, diary_date, is_encrypted)
                    VALUES (?, ?, ?, 0)
                ''', (title, content, diary_date))
            return cur.lastrowid
    
    def update_diary(self, diary_id: int, title: str, content: str, 
                     diary_date: str, is_encrypted: bool = False,
                     encrypted_data: Optional[bytes] = None,
                     nonce: Optional[bytes] = None, tag: Optional[bytes] = None) -> bool:
        """
        更新日记
        
        Args:
            diary_id: 日记ID
            title: 新标题
            content: 新内容
            diary_date: 新日期
            is_encrypted: 是否加密
            encrypted_data: 加密数据
            nonce: nonce
            tag: tag
            
        Returns:
            是否成功
        """
        with self.cursor() as cur:
            if is_encrypted and encrypted_data:
                cur.execute('''
                    UPDATE diaries 
                    SET title = ?, content = ?, diary_date = ?, is_encrypted = 1,
                        encrypted_data = ?, nonce = ?, tag = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', ('', '', diary_date, encrypted_data, nonce, tag, diary_id))
            else:
                cur.execute('''
                    UPDATE diaries 
                    SET title = ?, content = ?, diary_date = ?, is_encrypted = 0,
                        encrypted_data = NULL, nonce = NULL, tag = NULL,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (title, content, diary_date, diary_id))
            return cur.rowcount > 0
    
    def delete_diary(self, diary_id: int) -> bool:
        """
        删除日记
        
        Args:
            diary_id: 日记ID
            
        Returns:
            是否成功
        """
        with self.cursor() as cur:
            cur.execute('DELETE FROM diaries WHERE id = ?', (diary_id,))
            return cur.rowcount > 0
    
    def get_diary(self, diary_id: int) -> Optional[Dict[str, Any]]:
        """
        获取单个日记
        
        Args:
            diary_id: 日记ID
            
        Returns:
            日记字典或None
        """
        with self.cursor() as cur:
            cur.execute('SELECT * FROM diaries WHERE id = ?', (diary_id,))
            row = cur.fetchone()
            if row:
                return dict(row)
            return None
    
    def get_diaries_by_date(self, date: str) -> List[Dict[str, Any]]:
        """
        获取指定日期的所有日记
        
        Args:
            date: 日期（YYYY-MM-DD）
            
        Returns:
            日记列表
        """
        with self.cursor() as cur:
            cur.execute('''
                SELECT * FROM diaries 
                WHERE diary_date = ? 
                ORDER BY created_at DESC
            ''', (date,))
            return [dict(row) for row in cur.fetchall()]
    
    def get_diaries_by_date_range(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """
        获取指定日期范围内的所有日记
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            日记列表
        """
        with self.cursor() as cur:
            cur.execute('''
                SELECT * FROM diaries 
                WHERE diary_date BETWEEN ? AND ? 
                ORDER BY diary_date DESC, created_at DESC
            ''', (start_date, end_date))
            return [dict(row) for row in cur.fetchall()]
    
    def get_all_diaries(self) -> List[Dict[str, Any]]:
        """
        获取所有日记
        
        Returns:
            日记列表
        """
        with self.cursor() as cur:
            cur.execute('SELECT * FROM diaries ORDER BY diary_date DESC, created_at DESC')
            return [dict(row) for row in cur.fetchall()]
    
    def get_recent_diaries(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        获取最近的日记
        
        Args:
            limit: 返回数量限制
            
        Returns:
            日记列表
        """
        with self.cursor() as cur:
            cur.execute('''
                SELECT * FROM diaries 
                ORDER BY updated_at DESC 
                LIMIT ?
            ''', (limit,))
            return [dict(row) for row in cur.fetchall()]
    
    # ==================== 标签操作 ====================
    
    def create_tag(self, name: str, color: str = '#007AFF') -> int:
        """
        创建标签
        
        Args:
            name: 标签名称
            color: 标签颜色
            
        Returns:
            标签ID
        """
        with self.cursor() as cur:
            try:
                cur.execute('''
                    INSERT INTO tags (name, color) VALUES (?, ?)
                ''', (name, color))
                return cur.lastrowid
            except sqlite3.IntegrityError:
                # 标签已存在，返回现有ID
                cur.execute('SELECT id FROM tags WHERE name = ?', (name,))
                row = cur.fetchone()
                return row['id'] if row else -1
    
    def get_tag(self, tag_id: int) -> Optional[Dict[str, Any]]:
        """
        获取标签
        
        Args:
            tag_id: 标签ID
            
        Returns:
            标签字典或None
        """
        with self.cursor() as cur:
            cur.execute('SELECT * FROM tags WHERE id = ?', (tag_id,))
            row = cur.fetchone()
            return dict(row) if row else None
    
    def get_tag_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """
        通过名称获取标签
        
        Args:
            name: 标签名称
            
        Returns:
            标签字典或None
        """
        with self.cursor() as cur:
            cur.execute('SELECT * FROM tags WHERE name = ?', (name,))
            row = cur.fetchone()
            return dict(row) if row else None
    
    def get_all_tags(self) -> List[Dict[str, Any]]:
        """
        获取所有标签
        
        Returns:
            标签列表
        """
        with self.cursor() as cur:
            cur.execute('SELECT * FROM tags ORDER BY name')
            return [dict(row) for row in cur.fetchall()]
    
    def update_tag(self, tag_id: int, name: str = None, color: str = None) -> bool:
        """
        更新标签
        
        Args:
            tag_id: 标签ID
            name: 新名称
            color: 新颜色
            
        Returns:
            是否成功
        """
        with self.cursor() as cur:
            if name and color:
                cur.execute('''
                    UPDATE tags SET name = ?, color = ? WHERE id = ?
                ''', (name, color, tag_id))
            elif name:
                cur.execute('UPDATE tags SET name = ? WHERE id = ?', (name, tag_id))
            elif color:
                cur.execute('UPDATE tags SET color = ? WHERE id = ?', (color, tag_id))
            return cur.rowcount > 0
    
    def delete_tag(self, tag_id: int) -> bool:
        """
        删除标签
        
        Args:
            tag_id: 标签ID
            
        Returns:
            是否成功
        """
        with self.cursor() as cur:
            cur.execute('DELETE FROM tags WHERE id = ?', (tag_id,))
            return cur.rowcount > 0
    
    # ==================== 日记-标签关联操作 ====================
    
    def add_tag_to_diary(self, diary_id: int, tag_id: int) -> bool:
        """
        给日记添加标签
        
        Args:
            diary_id: 日记ID
            tag_id: 标签ID
            
        Returns:
            是否成功
        """
        with self.cursor() as cur:
            try:
                cur.execute('''
                    INSERT INTO diary_tags (diary_id, tag_id) VALUES (?, ?)
                ''', (diary_id, tag_id))
                return True
            except sqlite3.IntegrityError:
                # 已存在
                return False
    
    def remove_tag_from_diary(self, diary_id: int, tag_id: int) -> bool:
        """
        从日记移除标签
        
        Args:
            diary_id: 日记ID
            tag_id: 标签ID
            
        Returns:
            是否成功
        """
        with self.cursor() as cur:
            cur.execute('''
                DELETE FROM diary_tags WHERE diary_id = ? AND tag_id = ?
            ''', (diary_id, tag_id))
            return cur.rowcount > 0
    
    def set_diary_tags(self, diary_id: int, tag_ids: List[int]) -> None:
        """
        设置日记的所有标签
        
        Args:
            diary_id: 日记ID
            tag_ids: 标签ID列表
        """
        with self.cursor() as cur:
            # 先删除所有关联
            cur.execute('DELETE FROM diary_tags WHERE diary_id = ?', (diary_id,))
            # 添加新关联
            for tag_id in tag_ids:
                try:
                    cur.execute('''
                        INSERT INTO diary_tags (diary_id, tag_id) VALUES (?, ?)
                    ''', (diary_id, tag_id))
                except sqlite3.IntegrityError:
                    pass
    
    def get_diary_tags(self, diary_id: int) -> List[Dict[str, Any]]:
        """
        获取日记的所有标签
        
        Args:
            diary_id: 日记ID
            
        Returns:
            标签列表
        """
        with self.cursor() as cur:
            cur.execute('''
                SELECT t.* FROM tags t
                JOIN diary_tags dt ON t.id = dt.tag_id
                WHERE dt.diary_id = ?
                ORDER BY t.name
            ''', (diary_id,))
            return [dict(row) for row in cur.fetchall()]
    
    def get_diaries_by_tag(self, tag_id: int) -> List[Dict[str, Any]]:
        """
        获取包含指定标签的所有日记
        
        Args:
            tag_id: 标签ID
            
        Returns:
            日记列表
        """
        with self.cursor() as cur:
            cur.execute('''
                SELECT d.* FROM diaries d
                JOIN diary_tags dt ON d.id = dt.diary_id
                WHERE dt.tag_id = ?
                ORDER BY d.diary_date DESC, d.created_at DESC
            ''', (tag_id,))
            return [dict(row) for row in cur.fetchall()]
    
    # ==================== 图片操作 ====================
    
    def add_image(self, diary_id: int, file_path: str, file_name: str, file_size: int) -> int:
        """
        添加图片
        
        Args:
            diary_id: 日记ID
            file_path: 图片存储路径
            file_name: 原始文件名
            file_size: 文件大小（字节）
            
        Returns:
            图片ID
        """
        with self.cursor() as cur:
            cur.execute('''
                INSERT INTO images (diary_id, file_path, file_name, file_size)
                VALUES (?, ?, ?, ?)
            ''', (diary_id, file_path, file_name, file_size))
            return cur.lastrowid
    
    def get_diary_images(self, diary_id: int) -> List[Dict[str, Any]]:
        """
        获取日记的所有图片
        
        Args:
            diary_id: 日记ID
            
        Returns:
            图片列表
        """
        with self.cursor() as cur:
            cur.execute('''
                SELECT * FROM images WHERE diary_id = ? ORDER BY created_at
            ''', (diary_id,))
            return [dict(row) for row in cur.fetchall()]
    
    def delete_image(self, image_id: int) -> bool:
        """
        删除图片记录
        
        Args:
            image_id: 图片ID
            
        Returns:
            是否成功
        """
        with self.cursor() as cur:
            cur.execute('DELETE FROM images WHERE id = ?', (image_id,))
            return cur.rowcount > 0
    
    def get_image(self, image_id: int) -> Optional[Dict[str, Any]]:
        """
        获取图片信息
        
        Args:
            image_id: 图片ID
            
        Returns:
            图片字典或None
        """
        with self.cursor() as cur:
            cur.execute('SELECT * FROM images WHERE id = ?', (image_id,))
            row = cur.fetchone()
            return dict(row) if row else None
    
    # ==================== 搜索操作 ====================
    
    def search_diaries(self, keyword: str = None, tag_id: int = None,
                       start_date: str = None, end_date: str = None) -> List[Dict[str, Any]]:
        """
        搜索日记
        
        Args:
            keyword: 关键词（搜索标题和内容）
            tag_id: 标签ID过滤
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            符合条件的日记列表
        """
        query_parts = ['SELECT DISTINCT d.* FROM diaries d']
        conditions = []
        params = []
        
        # 标签过滤
        if tag_id:
            query_parts.append('JOIN diary_tags dt ON d.id = dt.diary_id')
            conditions.append('dt.tag_id = ?')
            params.append(tag_id)
        
        # 关键词搜索
        if keyword:
            conditions.append('(d.title LIKE ? OR d.content LIKE ?)')
            like_keyword = f'%{keyword}%'
            params.append(like_keyword)
            params.append(like_keyword)
        
        # 日期范围
        if start_date and end_date:
            conditions.append('d.diary_date BETWEEN ? AND ?')
            params.append(start_date)
            params.append(end_date)
        elif start_date:
            conditions.append('d.diary_date >= ?')
            params.append(start_date)
        elif end_date:
            conditions.append('d.diary_date <= ?')
            params.append(end_date)
        
        # 构建查询
        if conditions:
            query_parts.append('WHERE ' + ' AND '.join(conditions))
        
        query_parts.append('ORDER BY d.diary_date DESC, d.created_at DESC')
        
        query = ' '.join(query_parts)
        
        with self.cursor() as cur:
            cur.execute(query, params)
            return [dict(row) for row in cur.fetchall()]
    
    # ==================== 配置操作 ====================
    
    def set_config(self, key: str, value: str) -> None:
        """
        设置配置项
        
        Args:
            key: 配置键
            value: 配置值
        """
        with self.cursor() as cur:
            cur.execute('''
                INSERT INTO config (key, value) VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = ?, updated_at = CURRENT_TIMESTAMP
            ''', (key, value, value))
    
    def get_config(self, key: str, default: str = None) -> Optional[str]:
        """
        获取配置项
        
        Args:
            key: 配置键
            default: 默认值
            
        Returns:
            配置值或默认值
        """
        with self.cursor() as cur:
            cur.execute('SELECT value FROM config WHERE key = ?', (key,))
            row = cur.fetchone()
            return row['value'] if row else default
    
    # ==================== 统计操作 ====================
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计信息字典
        """
        with self.cursor() as cur:
            # 日记总数
            cur.execute('SELECT COUNT(*) as count FROM diaries')
            diary_count = cur.fetchone()['count']
            
            # 加密日记数
            cur.execute('SELECT COUNT(*) as count FROM diaries WHERE is_encrypted = 1')
            encrypted_count = cur.fetchone()['count']
            
            # 标签数
            cur.execute('SELECT COUNT(*) as count FROM tags')
            tag_count = cur.fetchone()['count']
            
            # 图片数
            cur.execute('SELECT COUNT(*) as count FROM images')
            image_count = cur.fetchone()['count']
            
            # 最早和最新的日记日期
            cur.execute('''
                SELECT MIN(diary_date) as earliest, MAX(diary_date) as latest 
                FROM diaries
            ''')
            date_row = cur.fetchone()
            
            return {
                'diary_count': diary_count,
                'encrypted_count': encrypted_count,
                'tag_count': tag_count,
                'image_count': image_count,
                'earliest_date': date_row['earliest'],
                'latest_date': date_row['latest'],
            }
