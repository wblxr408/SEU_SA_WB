"""
错误处理模块

提供统一的错误处理和日志记录机制
"""

import logging
from datetime import datetime
from dataclasses import dataclass
from typing import Optional
from pathlib import Path


@dataclass
class ErrorLog:
    """错误日志数据类"""
    timestamp: str
    error_type: str
    message: str
    failed_log: str
    line_number: Optional[int] = None
    component: Optional[str] = None


class ErrorHandler:
    """错误处理器"""
    
    def __init__(self, log_file: str = 'logs/error.log'):
        """
        初始化错误处理器
        
        Args:
            log_file: 错误日志文件路径
        """
        self.error_count = 0
        self.total_processed = 0
        self.error_logs = []
        
        # 配置日志记录器
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.logger = logging.getLogger('error_handler')
        self.logger.setLevel(logging.ERROR)
        
        # 文件处理器
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.ERROR)
        
        # 格式化器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
    
    def handle_parse_error(self, log_text: str, error: Exception, line_number: Optional[int] = None):
        """
        处理日志解析错误
        
        Args:
            log_text: 失败的日志文本
            error: 异常对象
            line_number: 行号（可选）
        """
        error_log = ErrorLog(
            timestamp=datetime.now().isoformat(),
            error_type='ParseError',
            message=str(error),
            failed_log=log_text,
            line_number=line_number,
            component='parser'
        )
        
        self._record_error(error_log)
    
    def handle_filter_error(self, log_text: str, error: Exception, component: str = 'filter'):
        """
        处理过滤器错误
        
        Args:
            log_text: 失败的日志文本
            error: 异常对象
            component: 组件名称
        """
        error_log = ErrorLog(
            timestamp=datetime.now().isoformat(),
            error_type='FilterError',
            message=str(error),
            failed_log=log_text,
            component=component
        )
        
        self._record_error(error_log)
    
    def handle_component_error(self, error: Exception, component: str, context: str = ''):
        """
        处理组件错误
        
        Args:
            error: 异常对象
            component: 组件名称
            context: 上下文信息
        """
        error_log = ErrorLog(
            timestamp=datetime.now().isoformat(),
            error_type='ComponentError',
            message=str(error),
            failed_log=context,
            component=component
        )
        
        self._record_error(error_log)
    
    def _record_error(self, error_log: ErrorLog):
        """记录错误"""
        self.error_count += 1
        self.error_logs.append(error_log)
        
        # 写入日志文件
        log_message = (
            f"[{error_log.error_type}] "
            f"Component: {error_log.component or 'unknown'}, "
            f"Message: {error_log.message}, "
            f"Failed Log: {error_log.failed_log[:100]}..."
        )
        if error_log.line_number:
            log_message += f", Line: {error_log.line_number}"
        
        self.logger.error(log_message)
    
    def increment_processed(self):
        """增加已处理计数"""
        self.total_processed += 1
    
    def get_error_rate(self) -> float:
        """
        获取错误率
        
        Returns:
            错误率（0-1之间）
        """
        if self.total_processed == 0:
            return 0.0
        return self.error_count / self.total_processed
    
    def check_error_threshold(self, threshold: float = 0.05) -> bool:
        """
        检查是否超过错误阈值
        
        Args:
            threshold: 错误率阈值（默认5%）
            
        Returns:
            是否超过阈值
        """
        error_rate = self.get_error_rate()
        if error_rate > threshold:
            warning_message = (
                f"警告: 错误率过高! "
                f"当前错误率: {error_rate*100:.2f}% "
                f"(阈值: {threshold*100:.2f}%)"
            )
            self.logger.warning(warning_message)
            print(f"\n⚠️  {warning_message}\n")
            return True
        return False
    
    def get_error_summary(self) -> dict:
        """
        获取错误摘要
        
        Returns:
            错误摘要字典
        """
        error_types = {}
        for error_log in self.error_logs:
            error_type = error_log.error_type
            error_types[error_type] = error_types.get(error_type, 0) + 1
        
        return {
            'total_errors': self.error_count,
            'total_processed': self.total_processed,
            'error_rate': self.get_error_rate(),
            'error_types': error_types,
            'recent_errors': [
                {
                    'timestamp': e.timestamp,
                    'type': e.error_type,
                    'message': e.message,
                    'component': e.component
                }
                for e in self.error_logs[-10:]  # 最近10条错误
            ]
        }
    
    def reset(self):
        """重置错误统计"""
        self.error_count = 0
        self.total_processed = 0
        self.error_logs.clear()


# 全局错误处理器实例
_global_error_handler = None


def get_error_handler() -> ErrorHandler:
    """获取全局错误处理器实例"""
    global _global_error_handler
    if _global_error_handler is None:
        _global_error_handler = ErrorHandler()
    return _global_error_handler
