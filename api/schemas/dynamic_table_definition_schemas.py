from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class DynamicTableColumn(BaseModel):
    name: str
    type: str
    nullable: Optional[bool] = True
    default: Optional[Any] = None

class RelationshipDefinition(BaseModel):
    name: str
    target_table: str
    relation_type: str
    back_populates: Optional[str]
    cascade: Optional[str]
    foreign_keys: Optional[List[str]]
    remote_side: Optional[List[str]]
    post_update: Optional[bool]

class DynamicTableDefinitionCreate(BaseModel):
    table_name: str
    columns: List[Dict[str, Any]]
    constraints: Optional[List[Dict[str, Any]]]
    relationships: Optional[List[RelationshipDefinition]]  # [advice from AI]
    description: Optional[str]

    class Config:
        json_schema_extra = {
            "example": {
                "table_name": "callstat-call",
                "columns": [
                    {"name": "call_id", "type": "String", "nullable": False},
                    {"name": "started_at", "type": "DateTime", "nullable": False},
                    {"name": "ended_at", "type": "DateTime", "nullable": False},
                    {"name": "duration_ms", "type": "Integer", "nullable": False}
                ],
                "constraints": [
                    {"type": "primary_key", "columns": ["call_id"]}
                ],
                "relationships": [
                    {
                        "name": "turns",
                        "target_table": "Turn",
                        "relation_type": "one_to_many",
                        "back_populates": "call",
                        "cascade": "all, delete-orphan",
                        "foreign_keys": [],
                        "remote_side": [],
                        "post_update": False
                    }
                ],
                "description": "콜 테이블 예시"
            }
        }

class DynamicTableDefinitionRead(BaseModel):
    id: int
    table_name: str
    columns: List[Dict[str, Any]]
    constraints: Optional[List[Dict[str, Any]]]
    relationships: Optional[List[RelationshipDefinition]]  # [advice from AI]
    description: Optional[str]

    class Config:
        from_attributes = True

class DynamicTableDefinitionUpdate(BaseModel):
    columns: Optional[List[Dict[str, Any]]]
    constraints: Optional[List[Dict[str, Any]]]
    relationships: Optional[List[RelationshipDefinition]]  # [advice from AI]
    description: Optional[str] 