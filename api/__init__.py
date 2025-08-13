# 엔드포인트 라우터 등록을 이곳에서 관리하며, prefix는 config의 settings에서 가져옴
from fastapi import APIRouter
from core.config import settings
from api.endpoints import tenant_endpoints, dynamic_table_definition_endpoints

api_router = APIRouter(prefix=settings.API_V1_STR)
api_router.include_router(tenant_endpoints.router)
api_router.include_router(dynamic_table_definition_endpoints.router)
