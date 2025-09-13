"""
Advanced Configuration Service
Handles all application configuration with environment variable support
"""

from typing import Optional, List
from pydantic import BaseModel, Field, field_validator
from pydantic_settings import BaseSettings
import os
from pathlib import Path

class DatabaseConfig(BaseModel):
    """Database configuration"""
    url: str = Field(..., description="Database connection URL")
    sqlite_path: Optional[str] = Field(None, description="SQLite database file path")
    echo: bool = Field(False, description="Echo SQL queries")
    pool_size: int = Field(5, description="Connection pool size")
    max_overflow: int = Field(10, description="Max overflow connections")

class RedisConfig(BaseModel):
    """Redis configuration"""
    url: str = Field(..., description="Redis connection URL")
    db: int = Field(0, description="Redis database number")
    max_connections: int = Field(20, description="Max Redis connections")

class AIModelConfig(BaseModel):
    """AI model configuration"""
    openai_api_key: str = Field(..., description="OpenAI API key")
    anthropic_api_key: str = Field(..., description="Anthropic API key")
    openai_model: str = Field("gpt-4-turbo-preview", description="OpenAI model name")
    anthropic_model: str = Field("claude-3-5-sonnet-20241022", description="Anthropic model name")
    embedding_model: str = Field("text-embedding-3-small", description="Embedding model")
    max_sync_pages: int = Field(20, description="Max pages to process synchronously")
    chunk_target_tokens: int = Field(400, description="Target tokens per chunk")
    chunk_overlap_tokens: int = Field(80, description="Overlap tokens between chunks")
    default_top_k: int = Field(6, description="Default top-k for retrieval")

class FileConfig(BaseModel):
    """File handling configuration"""
    max_size_bytes: int = Field(52428800, description="Maximum file size (50MB)")
    upload_dir: str = Field("./uploads", description="Upload directory")
    processed_dir: str = Field("./processed", description="Processed files directory")
    artifacts_dir: str = Field("./artifacts", description="Artifacts directory")
    allowed_extensions: List[str] = Field(
        [".pdf", ".docx", ".txt"], 
        description="Allowed file extensions"
    )

class ServerConfig(BaseModel):
    """Server configuration"""
    host: str = Field("0.0.0.0", description="Server host")
    port: int = Field(8001, description="Server port")
    debug: bool = Field(False, description="Debug mode")
    reload: bool = Field(False, description="Auto-reload on changes")
    workers: int = Field(1, description="Number of worker processes")

class LoggingConfig(BaseModel):
    """Logging configuration"""
    level: str = Field("INFO", description="Log level")
    format: str = Field("json", description="Log format (json/text)")
    file_path: Optional[str] = Field(None, description="Log file path")
    max_size_mb: int = Field(100, description="Max log file size in MB")
    backup_count: int = Field(5, description="Number of backup log files")

class CacheConfig(BaseModel):
    """Caching configuration"""
    embedding_ttl_days: int = Field(365, description="Embedding cache TTL in days")
    response_ttl_minutes: int = Field(60, description="Response cache TTL in minutes")
    max_cache_size_mb: int = Field(1024, description="Max cache size in MB")

class Settings(BaseSettings):
    """Main application settings"""
    
    # Database
    database_url: str = Field(..., env="DATABASE_URL")
    sqlite_db_path: Optional[str] = Field(None, env="SQLITE_DB_PATH")
    
    # Redis
    redis_url: str = Field(..., env="REDIS_URL")
    
    # AI Models
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    anthropic_api_key: str = Field(..., env="ANTHROPIC_API_KEY")
    openai_model: str = Field("gpt-4-turbo-preview", env="OPENAI_MODEL")
    anthropic_model: str = Field("claude-3-5-sonnet-20241022", env="ANTHROPIC_MODEL")
    embedding_model: str = Field("text-embedding-3-small", env="DEFAULT_EMBEDDING_MODEL")
    
    # Processing
    max_sync_pages: int = Field(20, env="MAX_SYNC_PAGES")
    chunk_target_tokens: int = Field(400, env="CHUNK_TARGET_TOKENS")
    chunk_overlap_tokens: int = Field(80, env="CHUNK_OVERLAP_TOKENS")
    default_top_k: int = Field(6, env="DEFAULT_TOP_K")
    
    # Files
    file_max_size_bytes: int = Field(52428800, env="FILE_MAX_SIZE_BYTES")
    upload_dir: str = Field("./uploads", env="UPLOAD_DIR")
    processed_dir: str = Field("./processed", env="PROCESSED_DIR")
    artifacts_dir: str = Field("./artifacts", env="ARTIFACTS_DIR")
    
    # Server
    host: str = Field("0.0.0.0", env="HOST")
    port: int = Field(8001, env="PORT")
    debug: bool = Field(False, env="DEBUG")
    
    # Logging
    log_level: str = Field("INFO", env="LOG_LEVEL")
    log_format: str = Field("json", env="LOG_FORMAT")
    
    # Cache
    embedding_cache_ttl_days: int = Field(365, env="EMBEDDING_CACHE_TTL_DAYS")
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
        "extra": "ignore"
    }
    
    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v):
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"Log level must be one of {valid_levels}")
        return v.upper()
    
    @field_validator("log_format")
    @classmethod
    def validate_log_format(cls, v):
        valid_formats = ["json", "text"]
        if v.lower() not in valid_formats:
            raise ValueError(f"Log format must be one of {valid_formats}")
        return v.lower()
    
    def get_database_config(self) -> DatabaseConfig:
        """Get database configuration"""
        return DatabaseConfig(
            url=self.database_url,
            sqlite_path=self.sqlite_db_path,
            echo=self.debug
        )
    
    def get_redis_config(self) -> RedisConfig:
        """Get Redis configuration"""
        return RedisConfig(url=self.redis_url)
    
    def get_ai_config(self) -> AIModelConfig:
        """Get AI model configuration"""
        return AIModelConfig(
            openai_api_key=self.openai_api_key,
            anthropic_api_key=self.anthropic_api_key,
            openai_model=self.openai_model,
            anthropic_model=self.anthropic_model,
            embedding_model=self.embedding_model,
            max_sync_pages=self.max_sync_pages,
            chunk_target_tokens=self.chunk_target_tokens,
            chunk_overlap_tokens=self.chunk_overlap_tokens,
            default_top_k=self.default_top_k
        )
    
    def get_file_config(self) -> FileConfig:
        """Get file handling configuration"""
        return FileConfig(
            max_size_bytes=self.file_max_size_bytes,
            upload_dir=self.upload_dir,
            processed_dir=self.processed_dir,
            artifacts_dir=self.artifacts_dir
        )
    
    def get_server_config(self) -> ServerConfig:
        """Get server configuration"""
        return ServerConfig(
            host=self.host,
            port=self.port,
            debug=self.debug
        )
    
    def get_logging_config(self) -> LoggingConfig:
        """Get logging configuration"""
        return LoggingConfig(
            level=self.log_level,
            format=self.log_format
        )
    
    def get_cache_config(self) -> CacheConfig:
        """Get caching configuration"""
        return CacheConfig(
            embedding_ttl_days=self.embedding_cache_ttl_days
        )
    
    def ensure_directories(self):
        """Ensure all required directories exist"""
        dirs_to_create = [
            self.upload_dir,
            self.processed_dir,
            self.artifacts_dir,
            f"{self.upload_dir}/cbse",
            f"{self.upload_dir}/icse",
            f"{self.artifacts_dir}/documents",
            f"{self.artifacts_dir}/questions"
        ]
        
        for dir_path in dirs_to_create:
            Path(dir_path).mkdir(parents=True, exist_ok=True)

# Global settings instance
settings = Settings()

def get_settings() -> Settings:
    """Get application settings"""
    return settings