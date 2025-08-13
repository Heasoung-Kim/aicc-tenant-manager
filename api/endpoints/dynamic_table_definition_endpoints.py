from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from sqlalchemy.orm import Session
from api.schemas.dynamic_table_definition_schemas import (
    DynamicTableDefinitionCreate,
    DynamicTableDefinitionRead,
    DynamicTableDefinitionUpdate,
)
from db.services.dynamic_table_definition_service import DynamicTableDefinitionService
from db.database import get_db

router = APIRouter(prefix="/dynamic-tables", tags=["dynamic-tables"])

@router.post("/", response_model=DynamicTableDefinitionRead, status_code=status.HTTP_201_CREATED)
def create_dynamic_table(definition: DynamicTableDefinitionCreate, db: Session = Depends(get_db)):
    service = DynamicTableDefinitionService(db)
    try:
        created = service.create_definition(
            table_name=definition.table_name,
            columns=[col.dict() if hasattr(col, "dict") else col for col in definition.columns],
            constraints=definition.constraints,
            relationships=[rel.dict() if hasattr(rel, "dict") else rel for rel in (definition.relationships or [])],  # [advice from AI]
            description=definition.description,
        )
        return created
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[DynamicTableDefinitionRead])
def list_dynamic_tables(db: Session = Depends(get_db)):
    service = DynamicTableDefinitionService(db)
    return service.get_all_definitions()

@router.get("/{table_name}", response_model=DynamicTableDefinitionRead)
def get_dynamic_table(table_name: str, db: Session = Depends(get_db)):
    service = DynamicTableDefinitionService(db)
    definition = service.get_definition(table_name)
    if not definition:
        raise HTTPException(status_code=404, detail="Dynamic table definition not found")
    return definition

@router.put("/{table_name}", response_model=DynamicTableDefinitionRead)
def update_dynamic_table(table_name: str, update: DynamicTableDefinitionUpdate, db: Session = Depends(get_db)):
    service = DynamicTableDefinitionService(db)
    update_data = update.dict(exclude_unset=True)
    if "relationships" in update_data and update_data["relationships"] is not None:
        update_data["relationships"] = [rel.dict() if hasattr(rel, "dict") else rel for rel in update_data["relationships"]]  # [advice from AI]
    updated = service.update_definition(table_name, update_data)
    if not updated:
        raise HTTPException(status_code=404, detail="Dynamic table definition not found or not updated")
    return updated

@router.delete("/{table_name}", status_code=status.HTTP_204_NO_CONTENT)
def delete_dynamic_table(table_name: str, db: Session = Depends(get_db)):
    service = DynamicTableDefinitionService(db)
    deleted = service.delete_definition(table_name)
    if not deleted:
        raise HTTPException(status_code=404, detail="Dynamic table definition not found")
    return None 