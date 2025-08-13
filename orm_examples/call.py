from sqlalchemy import Column, String, Integer, DateTime
from sqlalchemy.orm import relationship
from db.database import Base
from datetime import datetime

# 외부 시스템 연동 및 통계/조회 일관성을 위해 call_id를 PK로 사용, 메타 정보 컬럼 분리
class Call(Base):
    __tablename__ = 'callstat-call'
    call_id = Column(String(64), primary_key=True)  # 외부 부여 call_id
    started_at = Column(DateTime, nullable=False)
    ended_at = Column(DateTime, nullable=False)
    duration_ms = Column(Integer, nullable=False)
    consumer_phonenumber = Column(String(32))
    agent_id = Column(String(32))
    extension_number = Column(String(16))
    direction = Column(String(8))
    call_type = Column(String(8))
    tenant_id = Column(String(32))
    tenant_name = Column(String(64))
    created_at = Column(DateTime, default=datetime.utcnow)

    turns = relationship('Turn', back_populates='call', cascade='all, delete-orphan')
    groups = relationship('Group', back_populates='call', cascade='all, delete-orphan')
    keywords = relationship('Keyword', back_populates='call', cascade='all, delete-orphan')
    slots = relationship('Slot', back_populates='call', cascade='all, delete-orphan')