from sqlalchemy.orm import Session
from db.models.dynamic_table_definition_model import DynamicTableDefinition

class DynamicTableDefinitionRepository:
    """동적 테이블 정의 메타테이블 CRUD 레포지토리"""
    def __init__(self, db: Session):
        self.db = db

    def create(self, definition: DynamicTableDefinition):
        self.db.add(definition)
        self.db.commit()
        self.db.refresh(definition)
        return definition

    def get_by_table_name(self, table_name: str):
        return self.db.query(DynamicTableDefinition).filter_by(table_name=table_name).first()

    def get_all(self):
        return self.db.query(DynamicTableDefinition).all()

    def update(self, table_name: str, update_data: dict):
        definition = self.get_by_table_name(table_name)
        if not definition:
            return None
        for key, value in update_data.items():
            setattr(definition, key, value)
        self.db.commit()
        self.db.refresh(definition)
        return definition

    def delete(self, table_name: str):
        definition = self.get_by_table_name(table_name)
        if definition:
            self.db.delete(definition)
            self.db.commit()
        return definition 