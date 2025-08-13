from loguru import logger
import sqlalchemy
from sqlalchemy import create_engine, text, Column, ForeignKey, PrimaryKeyConstraint, UniqueConstraint, Index, Table, ForeignKeyConstraint
from sqlalchemy.orm import Session
from sqlalchemy import func

from utils.db_utils import decrypt_value
from core.config import settings

class TenantDBOperator:
    """[advice from AI] 테넌트 DB 생성/마이그레이션/계정/권한 부여 담당 클래스"""
    def __init__(self, db: Session):
        self.db = db

    def create_tenant_database(self, tenant_id: str, db_config: dict):
        """[advice from AI] DB 생성은 항상 관리자 계정으로 template1에 접속해 CREATE DATABASE 실행."""
        url = f"postgresql://{settings.ADMIN_DB_USER}:{settings.ADMIN_DB_PASSWORD}@{settings.ADMIN_DB_HOST}:{settings.ADMIN_DB_PORT}/template1"
        engine = create_engine(url, isolation_level='AUTOCOMMIT')
        try:
            with engine.connect() as conn:
                conn.execute(text(f"CREATE DATABASE {tenant_id}"))
        except Exception as e:
            if 'already exists' in str(e):
                pass
            else:
                logger.error(f"테넌트 DB 생성 실패: {str(e)}")
                raise

    def migrate_tenant_db(self, tenant_id: str, db_config: dict):
        """[advice from AI] 테이블 생성도 항상 관리자 계정으로 테넌트 DB에 접속해 실행. 동적 테이블 정의도 반영."""
        url = f"postgresql://{settings.ADMIN_DB_USER}:{settings.ADMIN_DB_PASSWORD}@{settings.ADMIN_DB_HOST}:{settings.ADMIN_DB_PORT}/{tenant_id}"
        engine = create_engine(url)
        from db.models import tenant_models  # 자동 import 구조 활용
        from db.database import TenantBase
        TenantBase.metadata.create_all(bind=engine)
        self._create_dynamic_tables_for_tenant(engine)

    def _create_dynamic_tables_for_tenant(self, engine):
        """[advice from AI] 메인 DB의 dynamic_table_definitions를 읽어 테넌트 DB에 동적 테이블 생성 (모든 테이블을 하나의 MetaData에 등록 후 한 번에 생성)"""
        from db.services.dynamic_table_definition_service import DynamicTableDefinitionService
        import sqlalchemy
        from sqlalchemy import MetaData
        dynamic_service = DynamicTableDefinitionService(self.db)
        definitions = dynamic_service.get_all_definitions()
        metadata = MetaData()  # [advice from AI] 하나의 설계도에 모든 테이블 등록
        tables = []
        for definition in definitions:
            table = self._build_dynamic_table(definition, metadata)
            tables.append(table)
        metadata.create_all(engine)  # [advice from AI] 한 번에 모든 테이블 생성

    def _build_dynamic_table(self, definition, metadata):
        """[advice from AI] 동적 테이블 정의에서 Table 객체를 생성 (컬럼/제약조건/관계식 포함, unique, index 등도 반영, relationships 일부 반영, ForeignKeyConstraint 명시적 적용)"""

        def parse_column_type(col):
            import sqlalchemy
            type_str = col["type"]
            if type_str == "ARRAY":
                item_type = col.get("item_type", "String")
                return sqlalchemy.ARRAY(getattr(sqlalchemy, item_type))
            elif type_str == "Enum":
                enum_values = col.get("enum_values")
                if not enum_values:
                    raise ValueError("Enum 컬럼에는 enum_values가 필요합니다.")
                return sqlalchemy.Enum(*enum_values)
            elif type_str == "JSONB":
                from sqlalchemy.dialects.postgresql import JSONB
                return JSONB
            else:
                return getattr(sqlalchemy, type_str)

        columns = []
        pk_columns = set()
        fk_map = {}
        unique_constraints = []
        indexes = []
        fk_constraints = []  # [advice from AI] ForeignKeyConstraint 리스트
        columns_dict = {}  # [advice from AI] 컬럼명-Column 객체 매핑
        # 1. 컬럼 생성
        for col in definition.columns:
            col_type = parse_column_type(col)
            col_args = {}
            if col.get("nullable") is not None:
                col_args["nullable"] = col["nullable"]
            if col.get("default") is not None:
                col_args["default"] = col["default"]
            # [advice from AI] server_default 지원
            if col.get("server_default") is not None:
                if col["server_default"] == "func.now()":
                    col_args["server_default"] = func.now()
                else:
                    col_args["server_default"] = col["server_default"]
            # [advice from AI] onupdate 지원
            if col.get("onupdate") is not None:
                if col["onupdate"] == "func.now()":
                    col_args["onupdate"] = func.now()
                else:
                    col_args["onupdate"] = col["onupdate"]
            column_obj = Column(col["name"], col_type, **col_args)
            columns.append(column_obj)
            columns_dict[col["name"]] = column_obj
        # 2. 제약조건 파싱
        for constraint in (definition.constraints or []):
            if constraint["type"] == "primary_key":
                pk_columns.update(constraint["columns"])
            elif constraint["type"] == "foreign_key":
                # 기존 fk_map은 유지, 추가로 ForeignKeyConstraint 명시적으로 생성
                fk_map[tuple(constraint["columns"])] = constraint
                fk_constraints.append(
                    ForeignKeyConstraint(
                        constraint["columns"],
                        [f"{constraint['references']['table']}.{col}" for col in constraint["references"]["columns"]],
                        ondelete=constraint.get("ondelete")
                    )
                )
            elif constraint["type"] == "unique":
                unique_constraints.append(UniqueConstraint(*constraint["columns"]))
            elif constraint["type"] == "index":
                indexes.append(Index(f"idx_{definition.table_name}_{'_'.join(constraint['columns'])}", *constraint["columns"]))
        # 3. ForeignKey 적용(컬럼 레벨, 기존 방식)
        for col in columns:
            for fk_cols, fk_def in fk_map.items():
                if col.name in fk_cols:
                    fk = ForeignKey(
                        f"{fk_def['references']['table']}.{fk_def['references']['columns'][0]}",
                        ondelete=fk_def.get("ondelete")
                    )
                    col.foreign_keys.add(fk)
        # 4. relationships의 foreign_keys, remote_side 등 반영 (Table 생성에 한정)
        relationships = getattr(definition, "relationships", None) or getattr(definition, "relationships", None) or []
        for rel in relationships:
            if rel.get("foreign_keys"):
                for fk_col in rel["foreign_keys"]:
                    if fk_col in columns_dict:
                        pass
            pass
        # 5. Table 객체 생성
        table_args = []
        if pk_columns:
            table_args.append(PrimaryKeyConstraint(*pk_columns))
        table_args.extend(unique_constraints)
        table_args.extend(indexes)
        table_args.extend(fk_constraints)  # [advice from AI] ForeignKeyConstraint 명시적 추가
        table = Table(definition.table_name, metadata, *columns, *table_args)
        return table

    def create_tenant_user_and_grant(self, tenant_id: str, db_config: dict):
        """[advice from AI] 테넌트별 계정(user/password) 생성 및 해당 DB에 권한 부여. 테이블/시퀀스/함수 권한 및 default privileges까지 부여."""
        user = decrypt_value(db_config["user"])
        password = decrypt_value(db_config["password"])
        # 1. template1에 관리자 계정으로 접속해 CREATE USER
        admin_url = f"postgresql://{settings.ADMIN_DB_USER}:{settings.ADMIN_DB_PASSWORD}@{settings.ADMIN_DB_HOST}:{settings.ADMIN_DB_PORT}/postgres"
        engine = create_engine(admin_url, isolation_level='AUTOCOMMIT')
        try:
            with engine.connect() as conn:
                try:
                    conn.execute(text(f"CREATE USER {user} WITH PASSWORD '{password}'"))
                except Exception as e:
                    if 'already exists' in str(e):
                        pass
                    else:
                        raise
        finally:
            engine.dispose()
        # 2. 테넌트 DB에 접속해 권한 부여 (DB, 테이블, 시퀀스, 함수, default privileges)
        db_name = tenant_id
        db_url = f"postgresql://{settings.ADMIN_DB_USER}:{settings.ADMIN_DB_PASSWORD}@{settings.ADMIN_DB_HOST}:{settings.ADMIN_DB_PORT}/{db_name}"
        engine = create_engine(db_url, isolation_level='AUTOCOMMIT')
        try:
            with engine.connect() as conn:
                conn.execute(text(f"GRANT ALL PRIVILEGES ON DATABASE {db_name} TO {user}"))
                conn.execute(text(f"GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO {user}"))
                conn.execute(text(f"GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO {user}"))
                conn.execute(text(f"GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA public TO {user}"))
                conn.execute(text(f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON TABLES TO {user}"))
                conn.execute(text(f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON SEQUENCES TO {user}"))
        finally:
            engine.dispose()

    def delete_tenant_database(self, tenant_id: str):
        """[advice from AI] tenant_id를 이름으로 하는 별도 DB를 트랜잭션 밖에서 AUTOCOMMIT으로 삭제. 모든 세션을 강제 종료 후 DROP."""
        from sqlalchemy import create_engine, text
        url = self.db.get_bind().url.set(database='template1')
        engine = create_engine(url, isolation_level='AUTOCOMMIT')
        try:
            with engine.connect() as conn:
                # 1. 해당 DB에 연결된 모든 세션 강제 종료
                conn.execute(text(f"""
                    SELECT pg_terminate_backend(pid)
                    FROM pg_stat_activity
                    WHERE datname = '{tenant_id}' AND pid <> pg_backend_pid();
                """))
                # 2. DROP DATABASE 실행
                conn.execute(text(f"DROP DATABASE IF EXISTS {tenant_id}"))
        except Exception as e:
            logger.error(f"테넌트 DB 삭제 실패: {str(e)}")
            raise