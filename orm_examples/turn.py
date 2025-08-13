from sqlalchemy import Column, String, Integer, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from db.database import Base
from datetime import datetime
import uuid

# 발화(Turn)별 정보, 외래키, 관계, 인덱스 포함
class Turn(Base):
    __tablename__ = 'callstat-turn'
    # id = Column(Integer, primary_key=True, autoincrement=True)
    id = Column(String(50), primary_key=True, index=True, default=lambda: f"turn_{uuid.uuid4()}")
    call_id = Column(String(64), ForeignKey('callstat-call.call_id', ondelete='CASCADE'), index=True)
    group_id=Column(String(50), ForeignKey('callstat-group.id', ondelete='CASCADE'), index=True)
    group_idx= Column(Integer, nullable=True, index=True)
    turn_idx = Column(Integer, nullable=False)
    role = Column(String(16), nullable=False)
    utterance = Column(Text, nullable=False)
    started_at = Column(DateTime, nullable=False)
    ended_at = Column(DateTime, nullable=False)
    duration_ms = Column(Integer, nullable=False)
    act = Column(String(32))
    created_at = Column(DateTime, default=datetime.utcnow)

    call = relationship('Call', back_populates='turns')
    group = relationship('Group', back_populates='turns')
    keyword = relationship('Keyword', back_populates='turns', cascade='all, delete-orphan')  # [advice from AI]
    slots = relationship('Slot', back_populates='turns', cascade='all, delete-orphan')  # [advice from AI]
