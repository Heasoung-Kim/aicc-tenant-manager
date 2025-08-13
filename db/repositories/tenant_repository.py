from sqlalchemy.orm import Session
from db.models.tenant_model import Tenant

class TenantRepository:
    """테넌트 메타데이터 CRUD 레포지토리 """
    def __init__(self, db: Session):
        self.db = db

    def create(self, tenant: Tenant):
        """테넌트 객체를 DB에 추가하고 커밋 후 반환합니다."""
        self.db.add(tenant)
        self.db.commit()
        self.db.refresh(tenant)
        return tenant

    def get_all(self):
        """모든 테넌트 객체를 조회합니다."""
        return self.db.query(Tenant).all()

    def get_by_id(self, tenant_id: str):
        """주어진 id의 테넌트 객체를 조회합니다."""
        return self.db.query(Tenant).filter(Tenant.id == tenant_id).first()

    def update(self, tenant_id: str, update_data: dict):
        """주어진 id의 테넌트 객체를 update_data로 수정합니다."""
        tenant = self.get_by_id(tenant_id)
        if not tenant:
            return None
        for key, value in update_data.items():
            setattr(tenant, key, value)
        self.db.commit()
        self.db.refresh(tenant)
        return tenant

    def delete(self, tenant_id: str):
        """주어진 id의 테넌트 객체를 삭제합니다."""
        tenant = self.get_by_id(tenant_id)
        if not tenant:
            return None
        self.db.delete(tenant)
        self.db.commit()
        return tenant 