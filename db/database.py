# db/database.py - 데이터베이스 연결 및 세션 관리
import os
from loguru import logger
from sqlalchemy import create_engine, inspect
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

from core.config import settings

# 환경 변수 로드
load_dotenv()

# 데이터베이스 URL 설정 (.env 파일에서 가져옴)

DATABASE_URL = f"postgresql://{settings.ADMIN_DB_USER}:{settings.ADMIN_DB_PASSWORD}@{settings.ADMIN_DB_HOST}:{settings.ADMIN_DB_PORT}/{settings.ADMIN_DB_NAME}"

# 연결할 DB 정보 로깅
logger.debug(f"DATABASE_URL: {DATABASE_URL}")
logger.debug(f"데이터베이스 연결: {DATABASE_URL.split('@')[1] if '@' in DATABASE_URL else DATABASE_URL}")

# 엔진 생성
engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_size=20,  # 서비스 트래픽에 맞게 조정
    max_overflow=30,  # 초과 허용 커넥션 수
    pool_timeout=30,  # 커넥션 대기 시간(초)
    pool_recycle=1800,  # 커넥션 재활용(초)
)

# 세션 관리
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 모델 기본 클래스 생성
# 메인 DB용 Base와 테넌트 DB용 Base를 분리 선언
MainBase = declarative_base()      # 메인 DB(tenants 테이블)
TenantBase = declarative_base()    # 테넌트 DB(사전 테이블)


# 데이터베이스 의존성 주입
def get_db():
    """
    데이터베이스 세션을 제공하는 의존성 주입 함수
    FastAPI의 Depends와 함께 사용됩니다.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 데이터베이스 초기화 함수
def init_db():
    """메인 DB에는 tenants 테이블만 생성되도록 개선. tenant_model만 import해서 MainBase로 테이블 생성."""
    try:
        logger.warning("데이터베이스 테이블 생성 시작")
        from db.models.tenant_model import Tenant  # tenants 테이블만 import
        MainBase.metadata.create_all(bind=engine)
        logger.info("데이터베이스 테이블 생성 완료")
    except Exception as e:
        logger.error(f"데이터베이스 초기화 중 오류 발생: {str(e)}")
        raise

    # 동적 DB 연결 함수 (스켈레톤)
def get_dynamic_engine(db_name: str):
    """테넌트별 DB 연결 엔진 반환 """
    url = f"postgresql://user:password@localhost/{db_name}"
    return create_engine(url, echo=True) 