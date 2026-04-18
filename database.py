import sqlite3
import os
from datetime import datetime
from typing import List, Tuple, Optional, Dict, Any
import threading
import atexit


class DatabaseManager:
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls, db_path: str = None):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
            return cls._instance
    
    def __init__(self, db_path: str = None):
        if self._initialized:
            return
            
        if db_path is None:
            db_path = os.path.join(os.path.dirname(__file__), 'attendance.db')
        self.db_path = db_path
        self._local = threading.local()
        self._initialized = True
        
        self._init_database()
        atexit.register(self._cleanup)
    
    def _get_connection(self) -> sqlite3.Connection:
        if not hasattr(self._local, 'conn') or self._local.conn is None:
            self._local.conn = sqlite3.connect(
                self.db_path,
                timeout=30.0,
                check_same_thread=False,
                isolation_level=None
            )
            self._local.conn.execute('PRAGMA journal_mode=WAL')
            self._local.conn.execute('PRAGMA synchronous=NORMAL')
            self._local.conn.execute('PRAGMA busy_timeout=30000')
            self._local.conn.execute('PRAGMA foreign_keys=ON')
            self._local.conn.row_factory = sqlite3.Row
        
        return self._local.conn
    
    def _close_connection(self):
        if hasattr(self._local, 'conn') and self._local.conn is not None:
            try:
                self._local.conn.commit()
                self._local.conn.close()
            except:
                pass
            self._local.conn = None
    
    def _cleanup(self):
        self._close_connection()
    
    def _migrate_database(self, conn):
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='attendance_records'")
        if not cursor.fetchone():
            return
        
        cursor.execute("PRAGMA table_info(attendance_records)")
        columns = [row['name'] for row in cursor.fetchall()]
        
        if 'rollcall_time' not in columns:
            print("正在迁移数据库，添加点名时间字段...")
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS attendance_records_new (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER NOT NULL,
                    class_id INTEGER NOT NULL,
                    date TEXT NOT NULL,
                    rollcall_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT NOT NULL,
                    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (student_id) REFERENCES students (id) ON DELETE CASCADE,
                    FOREIGN KEY (class_id) REFERENCES classes (id) ON DELETE CASCADE
                )
            ''')
            
            cursor.execute('''
                INSERT INTO attendance_records_new (student_id, class_id, date, status, create_time)
                SELECT student_id, class_id, date, status, create_time FROM attendance_records
            ''')
            
            cursor.execute('DROP TABLE attendance_records')
            cursor.execute('ALTER TABLE attendance_records_new RENAME TO attendance_records')
            
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_attendance_student ON attendance_records(student_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_attendance_class ON attendance_records(class_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_attendance_date ON attendance_records(date)')
            
            conn.commit()
            print("数据库迁移完成！")
    
    def _init_database(self):
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS classes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    class_id INTEGER NOT NULL,
                    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (class_id) REFERENCES classes (id) ON DELETE CASCADE,
                    UNIQUE (student_id, class_id)
                )
            ''')
            
            self._migrate_database(conn)
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS attendance_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER NOT NULL,
                    class_id INTEGER NOT NULL,
                    date TEXT NOT NULL,
                    rollcall_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT NOT NULL,
                    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (student_id) REFERENCES students (id) ON DELETE CASCADE,
                    FOREIGN KEY (class_id) REFERENCES classes (id) ON DELETE CASCADE
                )
            ''')
            
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_students_class ON students(class_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_attendance_student ON attendance_records(student_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_attendance_class ON attendance_records(class_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_attendance_date ON attendance_records(date)')
            
            conn.commit()
        except Exception as e:
            print(f"初始化数据库失败: {e}")
            raise
    
    def _execute_query(self, query: str, params: tuple = None, fetch: bool = False) -> Any:
        max_retries = 5
        retry_delay = 0.1
        
        for attempt in range(max_retries):
            try:
                conn = self._get_connection()
                cursor = conn.cursor()
                
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                
                conn.commit()
                
                if fetch:
                    result = cursor.fetchall()
                    return result
                return cursor.lastrowid
                
            except sqlite3.OperationalError as e:
                if "database is locked" in str(e) and attempt < max_retries - 1:
                    import time
                    time.sleep(retry_delay * (attempt + 1))
                    self._close_connection()
                    continue
                else:
                    raise
            except Exception:
                self._close_connection()
                raise
    
    def add_class(self, name: str) -> Tuple[bool, str]:
        try:
            query = 'INSERT INTO classes (name) VALUES (?)'
            class_id = self._execute_query(query, (name,))
            return True, f"班级添加成功，ID: {class_id}"
        except sqlite3.IntegrityError:
            return False, "班级名称已存在"
        except Exception as e:
            return False, f"添加班级失败: {str(e)}"

    def get_all_classes(self) -> List[Dict[str, Any]]:
        try:
            query = 'SELECT id, name, create_time FROM classes ORDER BY create_time DESC'
            rows = self._execute_query(query, fetch=True)
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"获取班级列表失败: {e}")
            return []

    def update_class(self, class_id: int, new_name: str) -> Tuple[bool, str]:
        try:
            query = 'UPDATE classes SET name = ? WHERE id = ?'
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(query, (new_name, class_id))
            conn.commit()
            
            if cursor.rowcount == 0:
                return False, "班级不存在"
            return True, "班级更新成功"
        except sqlite3.IntegrityError:
            return False, "班级名称已存在"
        except Exception as e:
            return False, f"更新班级失败: {str(e)}"

    def delete_class(self, class_id: int) -> Tuple[bool, str]:
        try:
            query = 'DELETE FROM classes WHERE id = ?'
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(query, (class_id,))
            conn.commit()
            
            if cursor.rowcount == 0:
                return False, "班级不存在"
            return True, "班级删除成功"
        except Exception as e:
            return False, f"删除班级失败: {str(e)}"

    def add_student(self, student_id: str, name: str, class_id: int) -> Tuple[bool, str]:
        try:
            query = 'INSERT INTO students (student_id, name, class_id) VALUES (?, ?, ?)'
            student_db_id = self._execute_query(query, (student_id, name, class_id))
            return True, f"学生添加成功，ID: {student_db_id}"
        except sqlite3.IntegrityError:
            return False, "该学号在当前班级已存在"
        except Exception as e:
            return False, f"添加学生失败: {str(e)}"

    def get_students_by_class(self, class_id: int, sort_by: str = 'student_id') -> List[Dict[str, Any]]:
        valid_sort = ['student_id', 'name']
        if sort_by not in valid_sort:
            sort_by = 'student_id'
        
        try:
            query = f'''
                SELECT id, student_id, name, class_id, create_time 
                FROM students 
                WHERE class_id = ? 
                ORDER BY {sort_by}
            '''
            rows = self._execute_query(query, (class_id,), fetch=True)
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"获取学生列表失败: {e}")
            return []

    def update_student(self, student_db_id: int, new_student_id: str, new_name: str) -> Tuple[bool, str]:
        try:
            query = 'UPDATE students SET student_id = ?, name = ? WHERE id = ?'
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(query, (new_student_id, new_name, student_db_id))
            conn.commit()
            
            if cursor.rowcount == 0:
                return False, "学生不存在"
            return True, "学生信息更新成功"
        except sqlite3.IntegrityError:
            return False, "该学号在当前班级已存在"
        except Exception as e:
            return False, f"更新学生信息失败: {str(e)}"

    def delete_student(self, student_db_id: int) -> Tuple[bool, str]:
        try:
            query = 'DELETE FROM students WHERE id = ?'
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(query, (student_db_id,))
            conn.commit()
            
            if cursor.rowcount == 0:
                return False, "学生不存在"
            return True, "学生删除成功"
        except Exception as e:
            return False, f"删除学生失败: {str(e)}"

    def batch_import_students(self, students_data: List[Tuple[str, str]], class_id: int) -> Tuple[bool, str, int, int]:
        imported = 0
        duplicates = 0
        errors = []
        
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT student_id FROM students WHERE class_id = ?', (class_id,))
            existing_ids = set(row['student_id'] for row in cursor.fetchall())
            
            seen_ids = set()
            for student_id, name in students_data:
                if not student_id or not name:
                    continue
                
                if student_id in existing_ids or student_id in seen_ids:
                    duplicates += 1
                    continue
                
                try:
                    cursor.execute(
                        'INSERT INTO students (student_id, name, class_id) VALUES (?, ?, ?)',
                        (student_id, name, class_id)
                    )
                    imported += 1
                    seen_ids.add(student_id)
                except sqlite3.IntegrityError:
                    duplicates += 1
                except Exception as e:
                    errors.append(str(e))
            
            conn.commit()
            
            if errors:
                return False, f"导入过程中出错: {'; '.join(errors)}", imported, duplicates
            return True, f"导入完成，成功导入 {imported} 人，跳过重复 {duplicates} 人", imported, duplicates
            
        except Exception as e:
            return False, f"导入失败: {str(e)}", imported, duplicates

    def add_attendance_record(self, student_id: int, class_id: int, date: str, status: str) -> Tuple[bool, str]:
        valid_status = ['出勤', '缺勤', '迟到', '请假']
        if status not in valid_status:
            return False, "无效的考勤状态"
        
        try:
            rollcall_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            query = '''
                INSERT INTO attendance_records (student_id, class_id, date, rollcall_time, status)
                VALUES (?, ?, ?, ?, ?)
            '''
            self._execute_query(query, (student_id, class_id, date, rollcall_time, status))
            return True, "考勤记录添加成功"
        except Exception as e:
            return False, f"添加考勤记录失败: {str(e)}"

    def get_attendance_by_date(self, class_id: int, date: str) -> List[Dict[str, Any]]:
        try:
            query = '''
                SELECT ar.id, ar.student_id, ar.class_id, ar.date, ar.rollcall_time, ar.status, 
                       s.student_id as student_number, s.name as student_name
                FROM attendance_records ar
                JOIN students s ON ar.student_id = s.id
                WHERE ar.class_id = ? AND ar.date = ?
                ORDER BY ar.rollcall_time DESC
            '''
            rows = self._execute_query(query, (class_id, date), fetch=True)
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"获取考勤记录失败: {e}")
            return []

    def get_student_attendance_stats(self, student_id: int) -> Dict[str, int]:
        try:
            query = '''
                SELECT status, COUNT(*) as count
                FROM attendance_records
                WHERE student_id = ?
                GROUP BY status
            '''
            rows = self._execute_query(query, (student_id,), fetch=True)
            
            stats = {'出勤': 0, '缺勤': 0, '迟到': 0, '请假': 0, '总次数': 0}
            for row in rows:
                if row['status'] in stats:
                    stats[row['status']] = row['count']
                    stats['总次数'] += row['count']
            return stats
        except Exception as e:
            print(f"获取学生统计失败: {e}")
            return {'出勤': 0, '缺勤': 0, '迟到': 0, '请假': 0, '总次数': 0}

    def get_class_attendance_stats(self, class_id: int) -> Dict[str, Any]:
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) as total FROM students WHERE class_id = ?', (class_id,))
            total_students = cursor.fetchone()['total'] or 0
            
            cursor.execute('''
                SELECT status, COUNT(*) as count
                FROM attendance_records
                WHERE class_id = ?
                GROUP BY status
            ''', (class_id,))
            rows = cursor.fetchall()
            
            cursor.execute('SELECT COUNT(*) as total FROM attendance_records WHERE class_id = ?', (class_id,))
            total_records = cursor.fetchone()['total'] or 0
            
            stats = {
                'total_students': total_students,
                '出勤': 0, '缺勤': 0, '迟到': 0, '请假': 0,
                'total_records': total_records
            }
            
            for row in rows:
                if row['status'] in stats:
                    stats[row['status']] = row['count']
            
            if stats['total_records'] > 0:
                stats['attendance_rate'] = round((stats['出勤'] / stats['total_records']) * 100, 2)
                stats['late_rate'] = round((stats['迟到'] / stats['total_records']) * 100, 2)
            else:
                stats['attendance_rate'] = 0.0
                stats['late_rate'] = 0.0
            
            return stats
        except Exception as e:
            print(f"获取班级统计失败: {e}")
            return {
                'total_students': 0,
                '出勤': 0, '缺勤': 0, '迟到': 0, '请假': 0,
                'total_records': 0,
                'attendance_rate': 0.0,
                'late_rate': 0.0
            }

    def get_high_risk_students(self, class_id: int, late_threshold: int = 5, absent_threshold: int = 3) -> List[Dict[str, Any]]:
        try:
            query = '''
                SELECT s.id as student_db_id, s.student_id, s.name,
                       SUM(CASE WHEN ar.status = '迟到' THEN 1 ELSE 0 END) as late_count,
                       SUM(CASE WHEN ar.status = '缺勤' THEN 1 ELSE 0 END) as absent_count,
                       COUNT(ar.id) as total_count
                FROM students s
                LEFT JOIN attendance_records ar ON s.id = ar.student_id
                WHERE s.class_id = ?
                GROUP BY s.id, s.student_id, s.name
                HAVING late_count >= ? OR absent_count >= ?
            '''
            rows = self._execute_query(query, (class_id, late_threshold, absent_threshold), fetch=True)
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"获取重点关注人员失败: {e}")
            return []
