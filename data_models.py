import json
import os
from datetime import datetime
from typing import List, Dict, Optional, Any
from logger_config import log_data_read, log_data_write, log_exception

DATA_DIR = "data"
ACTIVITIES_FILE = os.path.join(DATA_DIR, "activities.json")
REGISTRATIONS_FILE = os.path.join(DATA_DIR, "registrations.json")
ATTENDANCES_FILE = os.path.join(DATA_DIR, "attendances.json")

def ensure_data_dir():
    """确保数据目录存在"""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        from logger_config import log_operation
        log_operation("系统初始化", f"创建数据目录: {DATA_DIR}")

def load_json_file(file_path: str, default_value: Any) -> Any:
    """加载 JSON 文件"""
    ensure_data_dir()
    
    if not os.path.exists(file_path):
        log_data_read("JSON", file_path, success=True, error="文件不存在，使用默认值")
        return default_value
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            log_data_read("JSON", file_path, success=True)
            return data
    except json.JSONDecodeError as e:
        log_exception(e, f"解析 JSON 文件失败: {file_path}")
        return default_value
    except Exception as e:
        log_exception(e, f"读取文件失败: {file_path}")
        return default_value

def save_json_file(file_path: str, data: Any) -> bool:
    """保存 JSON 文件"""
    ensure_data_dir()
    
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)
            log_data_write("JSON", file_path, success=True)
            return True
    except Exception as e:
        log_exception(e, f"写入文件失败: {file_path}")
        return False

class ActivityManager:
    """活动管理类"""
    
    def __init__(self):
        self.activities = self.load_activities()
    
    def load_activities(self) -> List[Dict]:
        """加载活动数据"""
        return load_json_file(ACTIVITIES_FILE, [])
    
    def save_activities(self) -> bool:
        """保存活动数据"""
        return save_json_file(ACTIVITIES_FILE, self.activities)
    
    def create_activity(self, name: str, description: str, max_participants: int, 
                        start_time: str, end_time: str, location: str = "") -> Dict:
        """创建活动"""
        activity = {
            "id": self._generate_id(),
            "name": name,
            "description": description,
            "max_participants": max_participants,
            "start_time": start_time,
            "end_time": end_time,
            "location": location,
            "status": "active",  # active, closed
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        self.activities.append(activity)
        self.save_activities()
        
        from logger_config import log_operation
        log_operation("创建活动", f"活动ID: {activity['id']}, 名称: {name}")
        
        return activity
    
    def edit_activity(self, activity_id: str, **kwargs) -> Optional[Dict]:
        """编辑活动"""
        for activity in self.activities:
            if activity["id"] == activity_id:
                allowed_fields = ["name", "description", "max_participants", 
                                   "start_time", "end_time", "location", "status"]
                for key, value in kwargs.items():
                    if key in allowed_fields:
                        activity[key] = value
                
                activity["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self.save_activities()
                
                from logger_config import log_operation
                log_operation("编辑活动", f"活动ID: {activity_id}, 更新字段: {list(kwargs.keys())}")
                
                return activity
        
        from logger_config import log_operation
        log_operation("编辑活动失败", f"活动ID不存在: {activity_id}", "WARNING")
        return None
    
    def close_activity(self, activity_id: str) -> bool:
        """关闭活动"""
        result = self.edit_activity(activity_id, status="closed")
        if result:
            from logger_config import log_operation
            log_operation("关闭活动", f"活动ID: {activity_id}")
            return True
        return False
    
    def get_activity(self, activity_id: str) -> Optional[Dict]:
        """获取活动信息"""
        for activity in self.activities:
            if activity["id"] == activity_id:
                return activity
        return None
    
    def get_all_activities(self) -> List[Dict]:
        """获取所有活动"""
        return self.activities
    
    def _generate_id(self) -> str:
        """生成活动ID"""
        import time
        return f"ACT{int(time.time())}"

class RegistrationManager:
    """报名管理类"""
    
    def __init__(self, activity_manager: ActivityManager):
        self.activity_manager = activity_manager
        self.registrations = self.load_registrations()
    
    def load_registrations(self) -> List[Dict]:
        """加载报名数据"""
        return load_json_file(REGISTRATIONS_FILE, [])
    
    def save_registrations(self) -> bool:
        """保存报名数据"""
        return save_json_file(REGISTRATIONS_FILE, self.registrations)
    
    def register(self, activity_id: str, student_id: str, student_name: str, 
                 student_class: str, contact: str = "") -> Dict:
        """学生报名"""
        from logger_config import log_operation
        
        # 检查活动是否存在
        activity = self.activity_manager.get_activity(activity_id)
        if not activity:
            log_operation("报名失败", f"活动不存在: {activity_id}", "WARNING")
            return {"success": False, "message": "活动不存在"}
        
        # 检查活动是否已关闭
        if activity["status"] == "closed":
            log_operation("报名失败", f"活动已关闭: {activity_id}", "WARNING")
            return {"success": False, "message": "活动已关闭，无法报名"}
        
        # 检查是否过期（活动结束后才算过期）
        current_time = datetime.now()
        end_time = datetime.strptime(activity["end_time"], "%Y-%m-%d %H:%M:%S")
        if current_time > end_time:
            log_operation("报名失败", f"活动已过期: {activity_id}", "WARNING")
            return {"success": False, "message": "活动已结束，无法报名"}
        
        # 检查学号唯一性
        if self._is_student_registered(activity_id, student_id):
            log_operation("报名失败", f"学号重复: {student_id}, 活动: {activity_id}", "WARNING")
            return {"success": False, "message": "该学号已报名此活动"}
        
        # 检查人数上限
        current_count = self.get_registration_count(activity_id)
        if current_count >= activity["max_participants"]:
            log_operation("报名失败", f"人数超限: 活动{activity_id}, 当前{current_count}/上限{activity['max_participants']}", "WARNING")
            return {"success": False, "message": "报名人数已达上限"}
        
        # 创建报名记录
        registration = {
            "id": self._generate_id(),
            "activity_id": activity_id,
            "student_id": student_id,
            "student_name": student_name,
            "student_class": student_class,
            "contact": contact,
            "registered_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        self.registrations.append(registration)
        self.save_registrations()
        
        log_operation("报名成功", f"活动: {activity_id}, 学号: {student_id}, 姓名: {student_name}")
        
        return {"success": True, "message": "报名成功", "data": registration}
    
    def _is_student_registered(self, activity_id: str, student_id: str) -> bool:
        """检查学生是否已报名"""
        for reg in self.registrations:
            if reg["activity_id"] == activity_id and reg["student_id"] == student_id:
                return True
        return False
    
    def get_registration_count(self, activity_id: str) -> int:
        """获取活动报名人数"""
        return sum(1 for reg in self.registrations if reg["activity_id"] == activity_id)
    
    def get_activity_registrations(self, activity_id: str) -> List[Dict]:
        """获取活动的所有报名记录"""
        return [reg for reg in self.registrations if reg["activity_id"] == activity_id]
    
    def get_student_registration(self, activity_id: str, student_id: str) -> Optional[Dict]:
        """获取学生的报名记录"""
        for reg in self.registrations:
            if reg["activity_id"] == activity_id and reg["student_id"] == student_id:
                return reg
        return None
    
    def _generate_id(self) -> str:
        """生成报名ID"""
        import time
        return f"REG{int(time.time())}"

class AttendanceManager:
    """签到管理类"""
    
    def __init__(self, activity_manager: ActivityManager, registration_manager: RegistrationManager):
        self.activity_manager = activity_manager
        self.registration_manager = registration_manager
        self.attendances = self.load_attendances()
    
    def load_attendances(self) -> List[Dict]:
        """加载签到数据"""
        return load_json_file(ATTENDANCES_FILE, [])
    
    def save_attendances(self) -> bool:
        """保存签到数据"""
        return save_json_file(ATTENDANCES_FILE, self.attendances)
    
    def check_in(self, activity_id: str, student_id: str) -> Dict:
        """签到"""
        from logger_config import log_operation
        
        # 检查活动是否存在
        activity = self.activity_manager.get_activity(activity_id)
        if not activity:
            log_operation("签到失败", f"活动不存在: {activity_id}", "WARNING")
            return {"success": False, "message": "活动不存在"}
        
        # 检查学生是否已报名
        registration = self.registration_manager.get_student_registration(activity_id, student_id)
        if not registration:
            log_operation("签到失败", f"学生未报名: {student_id}, 活动: {activity_id}", "WARNING")
            return {"success": False, "message": "该学生未报名此活动"}
        
        # 检查是否已签到
        existing_attendance = self._get_student_attendance(activity_id, student_id)
        if existing_attendance and existing_attendance.get("check_in_time"):
            log_operation("签到失败", f"重复签到: {student_id}, 活动: {activity_id}", "WARNING")
            return {"success": False, "message": "该学生已签到"}
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if existing_attendance:
            # 更新已有记录
            existing_attendance["check_in_time"] = current_time
        else:
            # 创建新记录
            attendance = {
                "id": self._generate_id(),
                "activity_id": activity_id,
                "student_id": student_id,
                "student_name": registration["student_name"],
                "student_class": registration["student_class"],
                "check_in_time": current_time,
                "check_out_time": None
            }
            self.attendances.append(attendance)
        
        self.save_attendances()
        
        log_operation("签到成功", f"活动: {activity_id}, 学号: {student_id}, 姓名: {registration['student_name']}, 时间: {current_time}")
        
        return {"success": True, "message": "签到成功", "time": current_time}
    
    def check_out(self, activity_id: str, student_id: str) -> Dict:
        """签退"""
        from logger_config import log_operation
        
        # 检查活动是否存在
        activity = self.activity_manager.get_activity(activity_id)
        if not activity:
            log_operation("签退失败", f"活动不存在: {activity_id}", "WARNING")
            return {"success": False, "message": "活动不存在"}
        
        # 检查是否已签到
        existing_attendance = self._get_student_attendance(activity_id, student_id)
        if not existing_attendance or not existing_attendance.get("check_in_time"):
            log_operation("签退失败", f"未签到无法签退: {student_id}, 活动: {activity_id}", "WARNING")
            return {"success": False, "message": "该学生尚未签到，无法签退"}
        
        # 检查是否已签退
        if existing_attendance.get("check_out_time"):
            log_operation("签退失败", f"重复签退: {student_id}, 活动: {activity_id}", "WARNING")
            return {"success": False, "message": "该学生已签退"}
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        existing_attendance["check_out_time"] = current_time
        
        self.save_attendances()
        
        log_operation("签退成功", f"活动: {activity_id}, 学号: {student_id}, 姓名: {existing_attendance['student_name']}, 时间: {current_time}")
        
        return {"success": True, "message": "签退成功", "time": current_time}
    
    def _get_student_attendance(self, activity_id: str, student_id: str) -> Optional[Dict]:
        """获取学生的签到记录"""
        for att in self.attendances:
            if att["activity_id"] == activity_id and att["student_id"] == student_id:
                return att
        return None
    
    def get_activity_attendances(self, activity_id: str) -> List[Dict]:
        """获取活动的所有签到记录"""
        return [att for att in self.attendances if att["activity_id"] == activity_id]
    
    def get_check_in_count(self, activity_id: str) -> int:
        """获取活动签到人数"""
        return sum(1 for att in self.attendances 
                   if att["activity_id"] == activity_id and att.get("check_in_time"))
    
    def _generate_id(self) -> str:
        """生成签到ID"""
        import time
        return f"ATT{int(time.time())}"

class StatisticsManager:
    """统计管理类"""
    
    def __init__(self, activity_manager: ActivityManager, 
                 registration_manager: RegistrationManager, 
                 attendance_manager: AttendanceManager):
        self.activity_manager = activity_manager
        self.registration_manager = registration_manager
        self.attendance_manager = attendance_manager
    
    def get_activity_statistics(self, activity_id: str) -> Dict:
        """获取活动统计信息"""
        activity = self.activity_manager.get_activity(activity_id)
        if not activity:
            return {"success": False, "message": "活动不存在"}
        
        registration_count = self.registration_manager.get_registration_count(activity_id)
        check_in_count = self.attendance_manager.get_check_in_count(activity_id)
        
        check_in_rate = 0.0
        if registration_count > 0:
            check_in_rate = (check_in_count / registration_count) * 100
        
        return {
            "success": True,
            "activity_name": activity["name"],
            "max_participants": activity["max_participants"],
            "registration_count": registration_count,
            "check_in_count": check_in_count,
            "check_in_rate": round(check_in_rate, 2)
        }
    
    def get_class_statistics(self, activity_id: str, student_class: str = None) -> Dict:
        """按班级筛选统计"""
        activity = self.activity_manager.get_activity(activity_id)
        if not activity:
            return {"success": False, "message": "活动不存在"}
        
        registrations = self.registration_manager.get_activity_registrations(activity_id)
        attendances = self.attendance_manager.get_activity_attendances(activity_id)
        
        if student_class:
            registrations = [r for r in registrations if r["student_class"] == student_class]
            attendances = [a for a in attendances if a["student_class"] == student_class]
        
        registration_count = len(registrations)
        check_in_count = len([a for a in attendances if a.get("check_in_time")])
        
        check_in_rate = 0.0
        if registration_count > 0:
            check_in_rate = (check_in_count / registration_count) * 100
        
        return {
            "success": True,
            "filter_class": student_class,
            "registration_count": registration_count,
            "check_in_count": check_in_count,
            "check_in_rate": round(check_in_rate, 2)
        }
    
    def get_all_classes(self, activity_id: str) -> List[str]:
        """获取活动所有参与班级"""
        registrations = self.registration_manager.get_activity_registrations(activity_id)
        classes = list(set([r["student_class"] for r in registrations]))
        return sorted(classes)

class ExportManager:
    """导出管理类"""
    
    def __init__(self, activity_manager: ActivityManager,
                 registration_manager: RegistrationManager,
                 attendance_manager: AttendanceManager):
        self.activity_manager = activity_manager
        self.registration_manager = registration_manager
        self.attendance_manager = attendance_manager
    
    def export_registrations(self, activity_id: str, file_path: str) -> Dict:
        """导出报名表为CSV"""
        from logger_config import log_operation
        
        activity = self.activity_manager.get_activity(activity_id)
        if not activity:
            log_operation("导出失败", f"活动不存在: {activity_id}", "WARNING")
            return {"success": False, "message": "活动不存在"}
        
        registrations = self.registration_manager.get_activity_registrations(activity_id)
        
        try:
            with open(file_path, "w", encoding="utf-8-sig", newline="") as f:
                import csv
                writer = csv.writer(f)
                
                # 写入表头
                writer.writerow(["活动名称", activity["name"]])
                writer.writerow(["导出时间", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
                writer.writerow([])
                writer.writerow(["序号", "学号", "姓名", "班级", "联系方式", "报名时间"])
                
                # 写入数据
                for idx, reg in enumerate(registrations, 1):
                    writer.writerow([
                        idx,
                        reg["student_id"],
                        reg["student_name"],
                        reg["student_class"],
                        reg.get("contact", ""),
                        reg["registered_at"]
                    ])
            
            log_operation("导出报名表", f"活动: {activity_id}, 文件: {file_path}")
            return {"success": True, "message": f"导出成功，共 {len(registrations)} 条记录", "count": len(registrations)}
        
        except Exception as e:
            from logger_config import log_exception
            log_exception(e, f"导出报名表失败: {file_path}")
            return {"success": False, "message": f"导出失败: {str(e)}"}
    
    def export_attendances(self, activity_id: str, file_path: str) -> Dict:
        """导出签到表为CSV"""
        from logger_config import log_operation
        
        activity = self.activity_manager.get_activity(activity_id)
        if not activity:
            log_operation("导出失败", f"活动不存在: {activity_id}", "WARNING")
            return {"success": False, "message": "活动不存在"}
        
        attendances = self.attendance_manager.get_activity_attendances(activity_id)
        
        try:
            with open(file_path, "w", encoding="utf-8-sig", newline="") as f:
                import csv
                writer = csv.writer(f)
                
                # 写入表头
                writer.writerow(["活动名称", activity["name"]])
                writer.writerow(["导出时间", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
                writer.writerow([])
                writer.writerow(["序号", "学号", "姓名", "班级", "签到时间", "签退时间", "签到状态"])
                
                # 写入数据
                for idx, att in enumerate(attendances, 1):
                    check_in_status = "已签到" if att.get("check_in_time") else "未签到"
                    if att.get("check_out_time"):
                        check_in_status = "已签退"
                    
                    writer.writerow([
                        idx,
                        att["student_id"],
                        att["student_name"],
                        att["student_class"],
                        att.get("check_in_time", ""),
                        att.get("check_out_time", ""),
                        check_in_status
                    ])
            
            log_operation("导出签到表", f"活动: {activity_id}, 文件: {file_path}")
            return {"success": True, "message": f"导出成功，共 {len(attendances)} 条记录", "count": len(attendances)}
        
        except Exception as e:
            from logger_config import log_exception
            log_exception(e, f"导出签到表失败: {file_path}")
            return {"success": False, "message": f"导出失败: {str(e)}"}
    
    def clear_all_data(self, confirm: bool = False) -> Dict:
        """清空所有数据（需二次确认）"""
        from logger_config import log_operation
        
        if not confirm:
            return {"success": False, "message": "需要二次确认才能清空数据"}
        
        try:
            # 清空所有数据文件
            self.activity_manager.activities = []
            self.registration_manager.registrations = []
            self.attendance_manager.attendances = []
            
            self.activity_manager.save_activities()
            self.registration_manager.save_registrations()
            self.attendance_manager.save_attendances()
            
            log_operation("清空数据", "已清空所有活动、报名、签到数据", "WARNING")
            return {"success": True, "message": "数据已清空"}
        
        except Exception as e:
            from logger_config import log_exception
            log_exception(e, "清空数据失败")
            return {"success": False, "message": f"清空失败: {str(e)}"}
