"""
统一日志系统

提供统一的日志配置和管理
"""
import logging
import sys
from pathlib import Path
from typing import Optional


def setup_logger(
    name: str,
    level: int = logging.INFO,
    log_file: Optional[Path] = None,
    format_string: Optional[str] = None
) -> logging.Logger:
    """
    设置并返回一个配置好的 logger。
    
    Args:
        name: logger 名称（通常是模块名）
        level: 日志级别（默认 INFO）
        log_file: 日志文件路径（可选）
        format_string: 自定义格式字符串（可选）
    
    Returns:
        配置好的 logger 实例
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # 避免重复添加 handler
    if logger.handlers:
        return logger
    
    # 默认格式
    if format_string is None:
        format_string = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    formatter = logging.Formatter(format_string)
    
    # 控制台输出
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 文件输出（如果指定）
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """
    获取或创建 logger。
    
    如果 logger 已存在，直接返回；否则创建新的。
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        # 如果没有 handler，使用默认配置
        return setup_logger(name)
    return logger


# 默认 logger（用于快速使用）
default_logger = setup_logger("js_reverse")

