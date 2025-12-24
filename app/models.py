from sqlalchemy import Column, Integer, String, DateTime, Text, Enum
from sqlalchemy.sql import func
from datetime import datetime
from app.database import Base
import enum


class ServiceType(str, enum.Enum):
    MANICURE = "маникюр"
    PEDICURE = "педикюр"
    HAIRCUT = "стрижка"
    BROWS = "брови"
    HAIRSTYLE = "укладка"
    MAKEUP = "макияж"


class StatusType(str, enum.Enum):
    PENDING = "в ожидании"
    CONFIRMED = "подверждено"
    COMPLETED = "выполнено"
    CANCELLED = "отменено"


class Request(Base):
    __tablename__ = "requests"

    id = Column(Integer, primary_key=True, index=True)
    client_name = Column(String(100), nullable=False)
    client_phone = Column(String(20), nullable=False)
    service_type = Column(Enum(ServiceType), nullable=False)
    description = Column(Text)
    scheduled_date = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    status = Column(Enum(StatusType), default=StatusType.PENDING)