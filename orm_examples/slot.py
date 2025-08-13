from sqlalchemy import Column, String, Integer, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from db.database import Base
from datetime import datetime
import uuid

# 슬롯(Slot)별 정보, 외래키, 인덱스, 관계 포함
class Slot(Base):
    __tablename__ = 'callstat-slot'
    # id = Column(Integer, primary_key=True, autoincrement=True)
    id = Column(String(50), primary_key=True, index=True, default=lambda: f"slot_{uuid.uuid4()}")
    call_id = Column(String(64), ForeignKey('callstat-call.call_id', ondelete='CASCADE'), index=True)
    group_id = Column(String(50), ForeignKey('callstat-group.id', ondelete='CASCADE'), index=True)
    turn_id = Column(String(50), ForeignKey('callstat-turn.id', ondelete='CASCADE'), index=True)
    group_idx = Column(Integer, nullable=True, index=True)
    turn_idx = Column(Integer, nullable=True, index=True)
    slot_type = Column(String(32), nullable=False, index=True)
    slot_value = Column(String(128), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    call = relationship('Call', back_populates='slots')
    group = relationship('Group', back_populates='slots')
    turns = relationship('Turn', back_populates='slots')  # [advice from AI]
