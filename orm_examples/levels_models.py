from app.core.database import Base
import uuid
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship

class DepthLevel(Base):
    __tablename__ = 'depth_levels'

    # 1) 고유 ID: level_<uuid>
    id = Column(
        String(50),
        primary_key=True,
        default=lambda: f"level_{uuid.uuid4()}",
        nullable=False
    )

    # 2) 레벨 정보
    name        = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)

    # 3) 부모 참조 (동일한 String(50) 타입)
    parent_id = Column(
        String(50),
        ForeignKey('depth_levels.id', ondelete='CASCADE'),
        index=True,
        nullable=True
    )

    # 최상위(루트) 레벨 참조를 위한 root_id 컬럼 및 관계 추가
    root_id = Column(
        String(50),
        ForeignKey('depth_levels.id', ondelete='CASCADE'),
        index=True,
        nullable=True
    )

    # 4) 생성·수정 타임스탬프
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # 5) 관계 정의
    parent = relationship(
        'DepthLevel',
        back_populates='children',
        remote_side=[id],        # DepthLevel.id 컬럼이 "원격(부모)"임을 명시
        foreign_keys=[parent_id] # DepthLevel.parent_id 컬럼을 외래키로 사용
    )
    children = relationship(
        'DepthLevel',
        back_populates='parent',
        cascade='all, delete-orphan',
        foreign_keys=[parent_id]  # parent_id를 외래키로 명확히 지정
    )
    root = relationship(
        'DepthLevel',
        remote_side=[id],
        foreign_keys=[root_id],
        post_update=True  # 자기참조 관계에서 순환 참조 방지용
    )
