from sqlalchemy import Column, Integer, String, DateTime, Boolean, func
from sqlalchemy.dialects.postgresql import JSONB
import uuid

from db.database import MainBase

class Tenant(MainBase):
    __tablename__ = "tenants"  

    id = Column(String(50), primary_key=True, index=True, default=lambda: f"tenant_{str(uuid.uuid4()).replace('-', '_')}")
    name = Column(String, unique=True, nullable=False)
    meta = Column(JSONB, nullable=True, default=dict)
    db_config = Column(JSONB, nullable=True)  # 테넌트별 DB 접속 정보 (암호화된 user/password 등)
    created_at = Column(DateTime(timezone=True), server_default=func.now())  
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())  
    is_active = Column(Boolean, default=True)



    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "meta": self.meta,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }