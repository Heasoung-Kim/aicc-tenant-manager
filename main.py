import os
from loguru import logger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
import typer
from api import api_router
from db import initialize_database
from core.config import settings  # 환경설정 객체 import

cli = typer.Typer()

# 서버 초기화용 lifespan 함수 
def get_lifespan():
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        logger.info("서버 초기화 중... ")
        # DB 초기화 예시 
        db_initialized = initialize_database()
        if db_initialized:
            logger.info("데이터베이스 초기화 성공")
        else:
            logger.error("데이터베이스 초기화 실패")

        logger.info("서버 초기화 완료 ")

        yield
        logger.info("서버 종료 중... ")
        logger.info("서버 종료 완료 ")
    return lifespan

# FastAPI 앱 생성 함수 
def create_application() -> FastAPI:
    app = FastAPI(
        title="Tenant Management Service",  # 
        description="멀티테넌트 관리 API",
        version="0.1.0",
        lifespan=get_lifespan(),  # lifespan 함수 전달 
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["*"],
        max_age=3600,
    )
    
    app.include_router(api_router)
    @app.get("/")
    async def root():
        return {"message": "Tenant Management Service API가 실행 중입니다. /docs에서 API 문서를 확인하세요."}
    return app

app = create_application()

@cli.command()
def api(
    host: str = typer.Option(settings.HOST, help="서버 호스트"),
    port: int = typer.Option(settings.PORT, help="서버 포트"),
    reload: bool = typer.Option(settings.RELOAD, help="자동 리로드 여부")
):
    """FastAPI 서버를 실행합니다."""
    # 옵션 확장 시 아래에 추가 
    uvicorn.run("main:app", host=host, port=port, reload=reload)

if __name__ == "__main__":
    cli()  # CLI 진입점  