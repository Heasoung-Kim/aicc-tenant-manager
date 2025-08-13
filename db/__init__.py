import logging
from db.database import init_db


# 데이터베이스 초기화 함수
def initialize_database():
    """
    애플리케이션 시작 시 데이터베이스 초기화 함수
    """
    try:
        logging.info("데이터베이스 초기화 시작...")
        # 데이터베이스 테이블 생성
        init_db()

        logging.info("데이터베이스 초기화 완료")
        return True
    except Exception as e:
        logging.error(f"데이터베이스 초기화 실패: {str(e)}")
        return False

__all__ = ["initialize_database"]