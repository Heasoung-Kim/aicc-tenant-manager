from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class DBConfigSchema(BaseModel):
    type: str
    host: str
    port: int
    user: str
    password: str
    database: str

class TenantCreate(BaseModel):
    name: str
    db_config: DBConfigSchema  # ✅ 추가
    meta: Optional[Dict[str, Any]] = None
    type: str

class TenantRead(BaseModel):
    id: str
    name: str
    meta: Optional[Dict[str, Any]] = None  
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True  # Pydantic v2 호환

class TenantUpdate(BaseModel):
    """테넌트 정보 수정용 스키마. 모든 필드는 Optional."""
    name: Optional[str] = None
    meta: Optional[Dict[str, Any]] = None  