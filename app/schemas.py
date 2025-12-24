from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional
from app.models import ServiceType, StatusType


class RequestBase(BaseModel):
    client_name: str = Field(..., min_length=2, max_length=100)
    client_phone: str = Field(..., pattern=r'^\+?[1-9]\d{1,14}$')
    service_type: ServiceType
    description: Optional[str] = None
    scheduled_date: datetime


class RequestCreate(RequestBase):
    pass


class RequestUpdate(BaseModel):
    client_name: Optional[str] = Field(None, min_length=2, max_length=100)
    client_phone: Optional[str] = Field(None, pattern=r'^\+?[1-9]\d{1,14}$')
    service_type: Optional[ServiceType] = None
    description: Optional[str] = None
    scheduled_date: Optional[datetime] = None
    status: Optional[StatusType] = None


class RequestReschedule(BaseModel):
    new_date: datetime


class RequestInDB(RequestBase):
    id: int
    status: StatusType
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class RequestResponse(RequestInDB):
    pass