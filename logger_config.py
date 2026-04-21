import logging
import os
from datetime import datetime

LOG_FILE = "activity_sign.log"

def setup_logger():
    """配置日志系统"""
    logger = logging.getLogger("activity_sign")
    logger.setLevel(logging.DEBUG)
    
    # 避免重复添加处理器
    if logger.handlers:
        return logger
    
    # 创建文件处理器
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    
    # 创建控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # 创建格式化器
    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(module)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

def log_operation(operation, details="", level="INFO"):
    """记录操作日志"""
    logger = setup_logger()
    log_message = f"[{operation}] {details}"
    
    if level == "DEBUG":
        logger.debug(log_message)
    elif level == "INFO":
        logger.info(log_message)
    elif level == "WARNING":
        logger.warning(log_message)
    elif level == "ERROR":
        logger.error(log_message)
    elif level == "CRITICAL":
        logger.critical(log_message)

def log_data_read(data_type, file_path, success=True, error=""):
    """记录数据读取日志"""
    status = "成功" if success else "失败"
    message = f"读取{data_type}数据: {file_path} - {status}"
    if error:
        message += f" 错误: {error}"
    log_operation("数据读取", message, "INFO" if success else "ERROR")

def log_data_write(data_type, file_path, success=True, error=""):
    """记录数据写入日志"""
    status = "成功" if success else "失败"
    message = f"写入{data_type}数据: {file_path} - {status}"
    if error:
        message += f" 错误: {error}"
    log_operation("数据写入", message, "INFO" if success else "ERROR")

def log_exception(exception, context=""):
    """记录异常日志"""
    logger = setup_logger()
    message = f"异常发生: {context} - {str(exception)}"
    logger.exception(message)
