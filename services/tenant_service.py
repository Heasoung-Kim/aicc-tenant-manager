from db.repositories.tenant_repository import TenantRepository
from db.services.tenant_db_service import TenantDBService

class TenantService:
    """테넌트 비즈니스 로직 """
    def __init__(self, tenant_repo: TenantRepository, tenant_db_service: TenantDBService):
        self.tenant_repo = tenant_repo
        self.tenant_db_service = tenant_db_service

    def create_tenant(self, tenant_data):
        pass

    def list_tenants(self):
        pass 