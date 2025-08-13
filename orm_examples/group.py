from sqlalchemy import Column, String, Integer, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from db.database import Base
from datetime import datetime
import uuid

# 발화 그룹(Group)별 정보, 외래키, 관계 포함
class Group(Base):
    __tablename__ = 'callstat-group'
    # id = Column(Integer, primary_key=True, autoincrement=True)
    id = Column(String(50), primary_key=True, index=True, default=lambda: f"group_{uuid.uuid4()}")
    call_id = Column(String(64), ForeignKey('callstat-call.call_id', ondelete='CASCADE'), index=True)
    group_idx = Column(Integer, nullable=False)
    start_turn_idx = Column(Integer)
    end_turn_idx = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

    call = relationship('Call', back_populates='groups')
    turns = relationship('Turn', back_populates='group', cascade='all, delete-orphan')  # [advice from AI]
    keywords = relationship('Keyword', back_populates='group', cascade='all, delete-orphan')  # [advice from AI]
    slots = relationship('Slot', back_populates='group', cascade='all, delete-orphan')  # [advice from AI]
