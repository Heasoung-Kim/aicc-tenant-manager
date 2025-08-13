from db.repositories.dynamic_table_definition_repository import DynamicTableDefinitionRepository
from db.models.dynamic_table_definition_model import DynamicTableDefinition
from contextlib import contextmanager
from loguru import logger

class DynamicTableDefinitionService:
    """동적 테이블 정의 메타테이블 서비스 계층 (트랜잭션 컨텍스트 매니저 사용)"""
    def __init__(self, db):
        self.db = db
        self.repository = DynamicTableDefinitionRepository(db)

    @contextmanager
    def transaction(self):
        try:
            yield
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            logger.error(f"Transaction error: {str(e)}")
            raise

    def create_definition(self, table_name, columns, constraints=None, relationships=None, description=None):
        with self.transaction():
            definition = DynamicTableDefinition(
                table_name=table_name,
                columns=columns,
                constraints=constraints,
                relationships=relationships,  # [advice from AI]
                description=description
            )
            return self.repository.create(definition)

    def get_definition(self, table_name):
        return self.repository.get_by_table_name(table_name)

    def get_all_definitions(self):
        return self.repository.get_all()

    def update_definition(self, table_name, update_data):
        with self.transaction():
            return self.repository.update(table_name, update_data)

    def delete_definition(self, table_name):
        with self.transaction():
            return self.repository.delete(table_name) 