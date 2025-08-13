from fastapi import APIRouter, Depends, HTTPException, status, Request
from typing import List
from sqlalchemy.orm import Session
from api.schemas.tenant_schemas import TenantCreate, TenantRead, TenantUpdate
from db.services.tenant_db_service import TenantDBService
from db.database import get_db  # get_db 의존성 주입 함수가 있다고 가정
from utils.db_utils import decrypt_value
from utils.auth_util import auth_backend_dependency, auth_dependency

from core.config import settings


router = APIRouter(prefix="/tenants", tags=["tenants"])

# 테넌트 생성 엔드포인트
@router.post("/", response_model=TenantRead, status_code=status.HTTP_201_CREATED)
def create_tenant(tenant: TenantCreate, db: Session = Depends(get_db)):
    service = TenantDBService(db)
    try:
        created = service.add_tenant(tenant.model_dump())
        return created
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# 테넌트 전체 목록 조회 엔드포인트
@router.get("/", response_model=List[TenantRead])
def list_tenants(db: Session = Depends(get_db)):
    service = TenantDBService(db)
    return service.get_all_tenants()

# 전체 테넌트의 db-config를 반환하는 엔드포인트 (백엔드 간 인증 필요, HMAC 기반)
@router.get("/db-configs")
def get_all_db_configs(
    db: Session = Depends(get_db),
    _auth: bool = Depends(auth_backend_dependency)
):
    service = TenantDBService(db)
    tenants = service.get_all_tenants()
    configs = []
    for tenant in tenants:
        if tenant.db_config:
            config = tenant.db_config.copy()

            host = settings.ADMIN_DB_HOST
            port = settings.ADMIN_DB_PORT
            user = decrypt_value(config["user"])
            config["user"] = decrypt_value(config["user"])
            password = decrypt_value(config["password"])
            config["password"] = decrypt_value(config["password"])
            # configs.append({"tenant_id": tenant.id, "db_config": config})
            url = f"postgresql://{user}:{password}@{host}:{port}/{tenant.id}"
            configs.append({"db_url": url})



    return configs

# 단일 테넌트 조회 엔드포인트
@router.get("/{tenant_id}", response_model=TenantRead)
def get_tenant(tenant_id: str, db: Session = Depends(get_db)):
    service = TenantDBService(db)
    tenant = service.get_tenant(tenant_id)
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    return tenant

# 테넌트 정보 수정 엔드포인트
@router.put("/{tenant_id}", response_model=TenantRead)
def update_tenant(tenant_id: str, tenant_update: TenantUpdate, db: Session = Depends(get_db)):
    service = TenantDBService(db)
    updated = service.update_tenant(tenant_id, tenant_update.dict(exclude_unset=True))
    if not updated:
        raise HTTPException(status_code=404, detail="Tenant not found or not updated")
    return updated

# 테넌트 삭제 엔드포인트
@router.delete("/{tenant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tenant(tenant_id: str, db: Session = Depends(get_db)):
    service = TenantDBService(db)
    deleted = service.delete_tenant(tenant_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Tenant not found")
    return None 




# 테넌트 DB 접속정보 조회 엔드포인트 (인증/권한 정책은 추후 추가 예정)
@router.get("/{tenant_id}/db-config")
def get_tenant_db_config(
    tenant_id: str,
    db: Session = Depends(get_db),
    _auth: bool = Depends(auth_dependency)  # 인증/권한 체크 더미
):
    if not _auth:
        raise HTTPException(status_code=403, detail="권한 없음")
    service = TenantDBService(db)
    tenant = service.get_tenant(tenant_id)
    if not tenant or not tenant.db_config:
        raise HTTPException(status_code=404, detail="DB 접속 정보 없음")
    config = tenant.db_config.copy()
    user = decrypt_value(config["user"])
    password = decrypt_value(config["password"])
    host = settings.ADMIN_DB_HOST
    port = settings.ADMIN_DB_PORT
    dbname = config.get("database") or service.safe_db_name(tenant_id)
    url = f"postgresql://{user}:{password}@{host}:{port}/{dbname}"
    return {"db_url": url}