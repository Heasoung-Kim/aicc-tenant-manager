from loguru import logger
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from contextlib import contextmanager
from typing import Optional, List, Dict, Any
from fastapi import HTTPException
import uuid
import os

from core.config import settings
from db.repositories.tenant_repository import TenantRepository
from db.models.tenant_model import Tenant
from utils.db_utils import encrypt_value, decrypt_value
from db.services.tenant_db_operator import TenantDBOperator  # [advice from AI] 분리된 클래스 import

class TenantDBService:
    """테넌트 DB 생성/삭제 등 DB 레벨 작업"""

    def __init__(self, db: Session):
        self.db = db
        self.repository = TenantRepository(db)
        self.operator = TenantDBOperator(db)  # [advice from AI] DB 작업 위임용 인스턴스

    @contextmanager
    def transaction(self):
        """
        트랜잭션 컨텍스트 매니저 
        """
        try:
            yield
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            logger.error(f"Transaction error: {str(e)}")
            raise

    def safe_db_name(self, tenant_id: str) -> str:
        """DB 이름에 사용할 수 있도록 하이픈(-)을 밑줄(_)로 치환"""
        return tenant_id.replace("-", "_")

    # 아래 메서드들은 tenant_db_operator.py로 이동됨
    # def create_tenant_database(self, ...)
    # def migrate_tenant_db(self, ...)
    # def _create_dynamic_tables_for_tenant(self, ...)
    # def _build_dynamic_table(self, ...)
    # def create_tenant_user_and_grant(self, ...)

    def add_tenant(self, tenant_data: dict):
        """테넌트 생성 시 user/password를 랜덤 생성, 암호화하여 db_config에 저장. 이후 DB 생성 시 복호화해서 사용. 테넌트별 계정 생성 및 권한 부여."""
        from db.models.tenant_model import Tenant
        created = None
        try:
            # 1. user/password 랜덤 생성 및 암호화
            user = f"tenant_{uuid.uuid4().hex[:8]}"
            password = uuid.uuid4().hex
            db_config = tenant_data.get("db_config", {})
            db_config["user"] = encrypt_value(user)
            db_config["password"] = encrypt_value(password)
            tenant_data["db_config"] = db_config
            # 2. 메인 DB에 테넌트 정보 저장
            with self.transaction():
                tenant = Tenant(**tenant_data)
                created = self.repository.create(tenant)
            # 3. 트랜잭션 종료 후 별도 DB 생성 및 마이그레이션
            try:
                self.operator.create_tenant_database(created.id, db_config)  # [advice from AI] 분리된 메서드 사용
                self.operator.create_tenant_user_and_grant(created.id, db_config)  # [advice from AI]
                self.operator.migrate_tenant_db(created.id, db_config)  # [advice from AI]
            except Exception as db_create_exc:
                try:
                    self.operator.delete_tenant_database(created.id)  # [advice from AI] 예외 발생 시 생성된 테넌트 DB도 삭제
                except Exception as db_delete_exc:
                    logger.error(f"테넌트 DB 삭제 실패(고아 DB 가능성): {str(db_delete_exc)}")
                with self.transaction():
                    self.repository.delete(created.id)
                logger.error(f"테넌트 DB 생성/마이그레이션 실패, 메인 DB 롤백: {str(db_create_exc)}")
                raise HTTPException(status_code=500, detail="테넌트 DB 생성/마이그레이션 실패: " + str(db_create_exc))
            return created
        except IntegrityError as e:
            if 'unique constraint' in str(e.orig):
                raise HTTPException(status_code=409, detail="이미 존재하는 테넌트 이름입니다.")
            raise
        except Exception as e:
            logger.error(f"add_tenant error: {str(e)}")
            raise

    def get_tenant(self, tenant_id: str):
        """단일 테넌트 조회."""
        return self.repository.get_by_id(tenant_id)

    def get_all_tenants(self):
        """전체 테넌트 목록 조회."""
        return self.repository.get_all()

    def update_tenant(self, tenant_id: str, update_data: dict):
        """테넌트 정보 수정. 트랜잭션 관리 및 예외 처리 포함."""
        try:
            with self.transaction():
                return self.repository.update(tenant_id, update_data)
        except Exception as e:
            logger.error(f"update_tenant error: {str(e)}")
            raise

    def delete_tenant(self, tenant_id: str):
        """테넌트 DB를 먼저 삭제, 성공 시 메인 DB에서 tenants 레코드 삭제."""
        try:
            # 1. 테넌트 DB 삭제 (실패 시 예외 발생)
            self.delete_tenant_database(tenant_id)
            # 2. 메인 DB에서 tenants 레코드 삭제
            with self.transaction():
                deleted = self.repository.delete(tenant_id)
            return deleted
        except Exception as e:
            logger.error(f"delete_tenant error: {str(e)}")
            raise

    def delete_tenant_database(self, tenant_id: str):
        """tenant_id를 이름으로 하는 별도 DB를 트랜잭션 밖에서 AUTOCOMMIT으로 삭제. 모든 세션을 강제 종료 후 DROP."""
        from sqlalchemy import create_engine, text
        # db_name = self.safe_db_name(tenant_id)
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