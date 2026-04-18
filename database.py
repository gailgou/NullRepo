import sqlite3
import os
from datetime import datetime
from typing import List, Tuple, Optional, Dict, Any
import threading


class DatabaseManager:
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = os.path.join(os.path.dirname(__file__), 'attendance.db')
        self.db_path = db_path
        self._lock = threading.Lock()
        self._init_database()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=10.0, isolation_level=None)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_database(self):
        with self._lock:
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
                        FOREIGN KEY (class_id) REFERENCES classes (id),
                        UNIQUE (student_id, class_id)
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS attendance_records (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        student_id INTEGER NOT NULL,
                        class_id INTEGER NOT NULL,
                        date TEXT NOT NULL,
                        status TEXT NOT NULL,
                        create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (student_id) REFERENCES students (id),
                        FOREIGN KEY (class_id) REFERENCES classes (id),
                        UNIQUE (student_id, date)
                    )
                ''')
                
                conn.commit()
            finally:
                conn.close()

    def add_class(self, name: str) -> Tuple[bool, str]:
        try:
            with self._lock:
                conn = self._get_connection()
                try:
                    cursor = conn.cursor()
                    cursor.execute('INSERT INTO classes (name) VALUES (?)', (name,))
                    conn.commit()
                    class_id = cursor.lastrowid
                    return True, f"班级添加成功，ID: {class_id}"
                finally:
                    conn.close()
        except sqlite3.IntegrityError:
            return False, "班级名称已存在"
        except Exception as e:
            return False, f"添加班级失败: {str(e)}"

    def get_all_classes(self) -> List[Dict[str, Any]]:
        with self._lock:
            conn = self._get_connection()
            try:
                cursor = conn.cursor()
                cursor.execute('SELECT id, name, create_time FROM classes ORDER BY create_time DESC')
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
            finally:
                conn.close()

    def update_class(self, class_id: int, new_name: str) -> Tuple[bool, str]:
        try:
            with self._lock:
                conn = self._get_connection()
                try:
                    cursor = conn.cursor()
                    cursor.execute('UPDATE classes SET name = ? WHERE id = ?', (new_name, class_id))
                    if cursor.rowcount == 0:
                        return False, "班级不存在"
                    conn.commit()
                    return True, "班级更新成功"
                finally:
                    conn.close()
        except sqlite3.IntegrityError:
            return False, "班级名称已存在"
        except Exception as e:
            return False, f"更新班级失败: {str(e)}"

    def delete_class(self, class_id: int) -> Tuple[bool, str]:
        try:
            with self._lock:
                conn = self._get_connection()
                try:
                    cursor = conn.cursor()
                    
                    cursor.execute('DELETE FROM attendance_records WHERE class_id = ?', (class_id,))
                    cursor.execute('DELETE FROM students WHERE class_id = ?', (class_id,))
                    cursor.execute('DELETE FROM classes WHERE id = ?', (class_id,))
                    
                    if cursor.rowcount == 0:
                        return False, "班级不存在"
                    conn.commit()
                    return True, "班级删除成功"
                finally:
                    conn.close()
        except Exception as e:
            return False, f"删除班级失败: {str(e)}"

    def add_student(self, student_id: str, name: str, class_id: int) -> Tuple[bool, str]:
        try:
            with self._lock:
                conn = self._get_connection()
                try:
                    cursor = conn.cursor()
                    cursor.execute(
                        'INSERT INTO students (student_id, name, class_id) VALUES (?, ?, ?)',
                        (student_id, name, class_id)
                    )
                    conn.commit()
                    student_db_id = cursor.lastrowid
                    return True, f"学生添加成功，ID: {student_db_id}"
                finally:
                    conn.close()
        except sqlite3.IntegrityError:
            return False, "该学号在当前班级已存在"
        except Exception as e:
            return False, f"添加学生失败: {str(e)}"

    def get_students_by_class(self, class_id: int, sort_by: str = 'student_id') -> List[Dict[str, Any]]:
        valid_sort = ['student_id', 'name']
        if sort_by not in valid_sort:
            sort_by = 'student_id'
        
        with self._lock:
            conn = self._get_connection()
            try:
                cursor = conn.cursor()
                query = f'''
                    SELECT id, student_id, name, class_id, create_time 
                    FROM students 
                    WHERE class_id = ? 
                    ORDER BY {sort_by}
                '''
                cursor.execute(query, (class_id,))
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
            finally:
                conn.close()

    def update_student(self, student_db_id: int, new_student_id: str, new_name: str) -> Tuple[bool, str]:
        try:
            with self._lock:
                conn = self._get_connection()
                try:
                    cursor = conn.cursor()
                    cursor.execute('SELECT class_id FROM students WHERE id = ?', (student_db_id,))
                    row = cursor.fetchone()
                    if not row:
                        return False, "学生不存在"
                    
                    cursor.execute(
                        'UPDATE students SET student_id = ?, name = ? WHERE id = ?',
                        (new_student_id, new_name, student_db_id)
                    )
                    conn.commit()
                    return True, "学生信息更新成功"
                finally:
                    conn.close()
        except sqlite3.IntegrityError:
            return False, "该学号在当前班级已存在"
        except Exception as e:
            return False, f"更新学生信息失败: {str(e)}"

    def delete_student(self, student_db_id: int) -> Tuple[bool, str]:
        try:
            with self._lock:
                conn = self._get_connection()
                try:
                    cursor = conn.cursor()
                    cursor.execute('DELETE FROM attendance_records WHERE student_id = ?', (student_db_id,))
                    cursor.execute('DELETE FROM students WHERE id = ?', (student_db_id,))
                    if cursor.rowcount == 0:
                        return False, "学生不存在"
                    conn.commit()
                    return True, "学生删除成功"
                finally:
                    conn.close()
        except Exception as e:
            return False, f"删除学生失败: {str(e)}"

    def batch_import_students(self, students_data: List[Tuple[str, str]], class_id: int) -> Tuple[bool, str, int, int]:
        imported = 0
        duplicates = 0
        errors = []
        
        try:
            with self._lock:
                conn = self._get_connection()
                try:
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
                finally:
                    conn.close()
                    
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
            with self._lock:
                conn = self._get_connection()
                try:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO attendance_records (student_id, class_id, date, status)
                        VALUES (?, ?, ?, ?)
                        ON CONFLICT(student_id, date) DO UPDATE SET status = excluded.status
                    ''', (student_id, class_id, date, status))
                    conn.commit()
                    return True, "考勤记录添加成功"
                finally:
                    conn.close()
        except Exception as e:
            return False, f"添加考勤记录失败: {str(e)}"

    def get_attendance_by_date(self, class_id: int, date: str) -> List[Dict[str, Any]]:
        with self._lock:
            conn = self._get_connection()
            try:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT ar.id, ar.student_id, ar.class_id, ar.date, ar.status, 
                           s.student_id as student_number, s.name as student_name
                    FROM attendance_records ar
                    JOIN students s ON ar.student_id = s.id
                    WHERE ar.class_id = ? AND ar.date = ?
                ''', (class_id, date))
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
            finally:
                conn.close()

    def get_student_attendance_stats(self, student_id: int) -> Dict[str, int]:
        with self._lock:
            conn = self._get_connection()
            try:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT status, COUNT(*) as count
                    FROM attendance_records
                    WHERE student_id = ?
                    GROUP BY status
                ''', (student_id,))
                rows = cursor.fetchall()
                
                stats = {'出勤': 0, '缺勤': 0, '迟到': 0, '请假': 0}
                for row in rows:
                    if row['status'] in stats:
                        stats[row['status']] = row['count']
                return stats
            finally:
                conn.close()

    def get_class_attendance_stats(self, class_id: int) -> Dict[str, Any]:
        with self._lock:
            conn = self._get_connection()
            try:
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
                
                stats = {
                    'total_students': total_students,
                    '出勤': 0, '缺勤': 0, '迟到': 0, '请假': 0,
                    'total_records': 0
                }
                
                for row in rows:
                    if row['status'] in stats:
                        stats[row['status']] = row['count']
                        stats['total_records'] += row['count']
                
                if stats['total_records'] > 0:
                    stats['attendance_rate'] = round((stats['出勤'] / stats['total_records']) * 100, 2)
                    stats['late_rate'] = round((stats['迟到'] / stats['total_records']) * 100, 2)
                else:
                    stats['attendance_rate'] = 0.0
                    stats['late_rate'] = 0.0
                
                return stats
            finally:
                conn.close()

    def get_high_risk_students(self, class_id: int, late_threshold: int = 5, absent_threshold: int = 3) -> List[Dict[str, Any]]:
        with self._lock:
            conn = self._get_connection()
            try:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT s.id as student_db_id, s.student_id, s.name,
                           SUM(CASE WHEN ar.status = '迟到' THEN 1 ELSE 0 END) as late_count,
                           SUM(CASE WHEN ar.status = '缺勤' THEN 1 ELSE 0 END) as absent_count
                    FROM students s
                    LEFT JOIN attendance_records ar ON s.id = ar.student_id
                    WHERE s.class_id = ?
                    GROUP BY s.id, s.student_id, s.name
                    HAVING late_count >= ? OR absent_count >= ?
                ''', (class_id, late_threshold, absent_threshold))
                rows = cursor.fetchall()
                
                return [dict(row) for row in rows]
            finally:
                conn.close()
