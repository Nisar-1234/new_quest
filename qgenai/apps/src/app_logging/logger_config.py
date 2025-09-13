"""
Advanced Structured Logging Configuration
Uses structlog for comprehensive logging with JSON output support
"""

import structlog
import logging
import sys
from typing import Any, Dict
from datetime import datetime
from pathlib import Path
import json

def add_timestamp(logger, method_name: str, event_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Add timestamp to log events"""
    event_dict["timestamp"] = datetime.utcnow().isoformat() + "Z"
    return event_dict

def add_log_level(logger, method_name: str, event_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Add log level to events"""
    event_dict["level"] = method_name.upper()
    return event_dict

def add_logger_name(logger, method_name: str, event_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Add logger name to events"""
    if hasattr(logger, 'name'):
        event_dict["logger"] = logger.name
    return event_dict

def add_process_info(logger, method_name: str, event_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Add process information"""
    import os
    event_dict["process"] = {
        "pid": os.getpid(),
        "name": "qgenai-backend"
    }
    return event_dict

class PerformanceLogger:
    """Performance logging helper"""
    
    def __init__(self, logger_name: str):
        self.logger = structlog.get_logger(logger_name)
    
    async def log_operation(self, operation: str, func, *args, **kwargs):
        """Log operation with performance metrics"""
        import time
        import tracemalloc
        
        start_time = time.time()
        tracemalloc.start()
        
        try:
            self.logger.info(
                "Operation started",
                operation=operation,
                args_count=len(args),
                kwargs_keys=list(kwargs.keys())
            )
            
            result = await func(*args, **kwargs) if hasattr(func, '__await__') else func(*args, **kwargs)
            
            current, peak = tracemalloc.get_traced_memory()
            end_time = time.time()
            
            self.logger.info(
                "Operation completed",
                operation=operation,
                duration_seconds=round(end_time - start_time, 4),
                memory_current_mb=round(current / 1024 / 1024, 2),
                memory_peak_mb=round(peak / 1024 / 1024, 2),
                success=True
            )
            
            return result
            
        except Exception as e:
            end_time = time.time()
            
            self.logger.error(
                "Operation failed",
                operation=operation,
                duration_seconds=round(end_time - start_time, 4),
                error=str(e),
                error_type=type(e).__name__,
                success=False
            )
            raise
            
        finally:
            tracemalloc.stop()

class StructuredLogger:
    """Enhanced structured logger for different components"""
    
    def __init__(self, component: str):
        self.component = component
        self.logger = structlog.get_logger(component)
        self.performance = PerformanceLogger(component)
    
    def log_step(self, step: str, **context):
        """Log a processing step with context"""
        self.logger.info(
            "Processing step",
            step=step,
            component=self.component,
            **context
        )
    
    def log_error(self, error: Exception, operation: str, **context):
        """Log an error with full context"""
        self.logger.error(
            "Operation error",
            operation=operation,
            component=self.component,
            error=str(error),
            error_type=type(error).__name__,
            **context
        )
    
    def log_api_request(self, method: str, path: str, **context):
        """Log API request"""
        self.logger.info(
            "API request",
            method=method,
            path=path,
            component="api",
            **context
        )
    
    def log_api_response(self, method: str, path: str, status_code: int, 
                        duration_ms: float, **context):
        """Log API response"""
        self.logger.info(
            "API response",
            method=method,
            path=path,
            status_code=status_code,
            duration_ms=duration_ms,
            component="api",
            **context
        )
    
    def log_database_operation(self, operation: str, table: str, **context):
        """Log database operation"""
        self.logger.info(
            "Database operation",
            operation=operation,
            table=table,
            component="database",
            **context
        )
    
    def log_ai_request(self, model: str, provider: str, tokens_used: int = None, **context):
        """Log AI model request"""
        self.logger.info(
            "AI request",
            model=model,
            provider=provider,
            tokens_used=tokens_used,
            component="ai",
            **context
        )
    
    def log_document_processing(self, document_id: str, operation: str, **context):
        """Log document processing"""
        self.logger.info(
            "Document processing",
            document_id=document_id,
            operation=operation,
            component="document",
            **context
        )
    
    def log_question_generation(self, document_id: str, questions_count: int, 
                               quality_score: float = None, **context):
        """Log question generation"""
        self.logger.info(
            "Question generation",
            document_id=document_id,
            questions_count=questions_count,
            quality_score=quality_score,
            component="question_generation",
            **context
        )

def setup_logging(log_level: str = "INFO", log_format: str = "json", 
                 log_file: str = None) -> None:
    """Setup structured logging configuration"""
    
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, log_level.upper())
    )
    
    # Configure processors based on format
    processors = [
        add_timestamp,
        add_log_level,
        add_logger_name,
        add_process_info,
        structlog.processors.StackInfoRenderer(),
        structlog.dev.set_exc_info,
    ]
    
    if log_format == "json":
        processors.append(structlog.processors.JSONRenderer())
    else:
        processors.extend([
            structlog.dev.ConsoleRenderer(colors=True),
        ])
    
    # Configure structlog
    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Setup file logging if specified
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(getattr(logging, log_level.upper()))
        logging.getLogger().addHandler(file_handler)

def get_logger(name: str) -> StructuredLogger:
    """Get a structured logger instance"""
    return StructuredLogger(name)

# Application loggers
app_logger = get_logger("qgenai")
api_logger = get_logger("api")
database_logger = get_logger("database")
ai_logger = get_logger("ai")
document_logger = get_logger("document")
question_logger = get_logger("question")