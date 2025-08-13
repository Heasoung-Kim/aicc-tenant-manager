from sqlalchemy import Column, String, Integer, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from db.database import Base
from datetime import datetime
import uuid

# 키워드(Keyword)별 정보, 외래키, 인덱스, 관계 포함
class Keyword(Base):
    __tablename__ = 'callstat-keyword'
    # id = Column(Integer, primary_key=True, autoincrement=True)
    id = Column(String(50), primary_key=True, index=True, default=lambda: f"keyword_{uuid.uuid4()}")
    call_id = Column(String(64), ForeignKey('callstat-call.call_id', ondelete='CASCADE'), index=True)
    group_id=Column(String(50), ForeignKey('callstat-group.id', ondelete='CASCADE'), index=True)
    turn_id = Column(String(50), ForeignKey('callstat-turn.id', ondelete='CASCADE'), index=True)
    group_idx = Column(Integer, nullable=True, index=True)
    turn_idx = Column(Integer, nullable=True, index=True)
    keyword = Column(String(64), nullable=False, index=True)
    freq = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)

    call = relationship('Call', back_populates='keywords')
    group = relationship('Group', back_populates='keywords')
    turns = relationship('Turn', back_populates='keyword')  # [advice from AI]
