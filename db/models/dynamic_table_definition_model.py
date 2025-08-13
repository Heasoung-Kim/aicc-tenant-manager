from sqlalchemy import Column, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from db.database import MainBase

class DynamicTableDefinition(MainBase):
    """동적 테이블 정의 메타테이블 모델"""
    __tablename__ = "dynamic_table_definitions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    table_name = Column(String, unique=True, nullable=False)
    columns = Column(JSONB, nullable=False)  # 예: [{"name": "foo", "type": "String"}, ...]
    constraints = Column(JSONB, nullable=True)
    relationships = Column(JSONB, nullable=True)  # [advice from AI] 관계형 정보 추가
    description = Column(String, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "table_name": self.table_name,
            "columns": self.columns,
            "constraints": self.constraints,
            "relationships": self.relationships,  # [advice from AI]
            "description": self.description,
        } 