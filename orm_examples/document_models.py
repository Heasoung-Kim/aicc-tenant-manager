from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, ARRAY, Enum as SqlEnum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import List, Optional
import uuid

from app.core.database import Base
from app.models.document_models import DocumentType

class DocumentModel(Base):
    """다양한 포맷의 문서 메타데이터 저장 모델"""
    __tablename__ = "documents"

    id = Column(String(50), primary_key=True, index=True, default=lambda: f"document_{uuid.uuid4()}")
    file_name = Column(String(255), nullable=False)
    document_name = Column(String(255), nullable=True)
    file_path = Column(Text, nullable=False)
    file_hash = Column(String(64), nullable=False, index=True)
    page_count = Column(Integer, nullable=False)
    ignore_page = Column(ARRAY(Integer), nullable=True)
    ignore_words = Column(ARRAY(String(255)), nullable=True)
    upload_date = Column(DateTime, nullable=False, default=datetime.now)
    store_id = Column(String(255), nullable=False, index=True)
    is_active = Column(Boolean, default=False)
    is_approved = Column(Boolean, default=False)
    updated_at = Column(DateTime, nullable=False, default=datetime.now, onupdate=datetime.now)
    processing_status = Column(String(20), nullable=True, default="pending")
    processing_task_id = Column(String(50), nullable=True)
    processing_error = Column(Text, nullable=True)
    processing_started_at = Column(DateTime, nullable=True)
    processing_completed_at = Column(DateTime, nullable=True)
    document_type = Column(SqlEnum(DocumentType), nullable=False, default=DocumentType.PDF)  # 문서 타입
    hit_count = Column(Integer, nullable=False, default=0)

    # 관계 정의
    pages = relationship("DocumentPage", back_populates="document", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Document(id={self.id}, name={self.file_name}, type={self.document_type})>"


class DocumentPage(Base):
    """문서별 페이지/시트/슬라이드 등 컨텐츠 저장 모델"""
    __tablename__ = "document_page"

    id = Column(String(50), primary_key=True, index=True, default=lambda: f"page_{uuid.uuid4()}")
    document_id = Column(String(50), ForeignKey("documents.id"), nullable=False)
    document_name = Column(String(255), nullable=True)
    page_number = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)
    keywords = Column(ARRAY(Text), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.now)
    hit_count = Column(Integer, nullable=False, default=0)

    # 관계 정의
    document = relationship("DocumentModel", back_populates="pages")

    def __repr__(self):
        return f"<DocumentPage(id={self.id}, page={self.page_number})>"

    class Config:
        from_attributes = True