import hmac
import hashlib
import time
from fastapi import Request, HTTPException
from loguru import logger

from core.config import settings


DB_SECRET_KEY = settings.DB_SECRET_KEY

# 인증/권한 체크용 더미 의존성 함수 (실제 구현은 추후 추가)
def auth_dependency(request: Request):
    # TODO: 실제 인증/권한 체크 로직으로 대체
    x_auth_token = request.headers.get('X-auth-token')
    logger.info(f'x_auth_token: {x_auth_token}')

    return x_auth_token == "token_text"
    # return True


# HMAC 기반 인증 토큰 생성 함수
def generate_auth_token(timestamp: str) -> str:
    msg = f"{timestamp}".encode()
    return hmac.new(DB_SECRET_KEY.encode(), msg, hashlib.sha256).hexdigest()

# HMAC 기반 백엔드 간 인증 의존성 함수
def auth_backend_dependency(request: Request):

    x_internal_auth = request.headers.get("X-Internal-Auth")
    x_internal_timestamp = request.headers.get("X-Internal-Timestamp")
    if not x_internal_auth or not x_internal_timestamp:
        raise HTTPException(status_code=403, detail="인증 헤더 누락")
    expected_token = generate_auth_token(x_internal_timestamp)
    try:
        if abs(time.time() - int(x_internal_timestamp)) > 60:
            raise HTTPException(status_code=403, detail="인증 토큰 만료")
    except Exception:
        raise HTTPException(status_code=403, detail="타임스탬프 형식 오류")
    if not hmac.compare_digest(x_internal_auth, expected_token):
        raise HTTPException(status_code=403, detail="권한 없음 (백엔드 인증)")
    return True 