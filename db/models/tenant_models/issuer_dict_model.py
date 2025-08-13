import uuid
from sqlalchemy import Column, String, Boolean, DateTime, func, UniqueConstraint
from db.database import TenantBase


class IssueWordDict(TenantBase):
    """이슈어 사전 모델"""
    __tablename__ = "dictionary_issuer_dict"

    id = Column(String(50), primary_key=True, index=True, default=lambda: f"issuer_{uuid.uuid4()}")
    word = Column(String, unique=False, index=True, nullable=False)
    pos = Column(String, nullable=False)
    meaning = Column(String, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    __table_args__ = (
        UniqueConstraint('word', name='uix_issuer_dict_word'),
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
