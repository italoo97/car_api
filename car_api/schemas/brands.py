from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, field_validator


class BrandSchema(BaseModel):
    name: str
    is_active: bool = True
    description: Optional[str] = None

    @field_validator('name')
    def name_min_length(cls, v):
        if len(v.strip()) < 2:
            raise ValueError('Nome da marca deve ter pelo menos 2 caracteres')
        return v.strip()


class BrandPublicSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    is_active: bool
    description: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime]


class BrandUpdateSchema(BaseModel):
    name: Optional[str] = None
    is_active: Optional[bool] = True
    description: Optional[str] = None

    @field_validator('name')
    def name_min_length(cls, v):
        if v is not None and len(v.strip()) < 2:
            raise ValueError('Nome da marca deve ter pelo menos 2 caracteres')
        return v.strip() if v is not None else v


class BrandListPublicSchema(BaseModel):
    brands: List[BrandPublicSchema]
    offset: int
    limit: int
