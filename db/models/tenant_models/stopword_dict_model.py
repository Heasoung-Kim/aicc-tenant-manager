import uuid
from sqlalchemy import Column, String, Boolean, DateTime, func, UniqueConstraint
from db.database import TenantBase

class StopwordDict(TenantBase):
    """불용어 사전 모델"""
    __tablename__ = "dictionary_stopword_dict"

    id = Column(String(50), primary_key=True, index=True, default=lambda: f"stopword_{uuid.uuid4()}")
    word = Column(String, unique=False, index=True, nullable=False)
    pos = Column(String, nullable=True)      # 불용어는 품사 태그가 없을 수도 있음
    meaning = Column(String, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    source = Column(String(16), nullable=False, default="llm")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    __table_args__ = (
        UniqueConstraint('word', name='uix_stopword_dict_word'),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "word": self.word,
            "pos": self.pos,
            "meaning": self.meaning,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }