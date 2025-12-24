from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.orm import selectinload
from typing import List, Optional
from datetime import datetime
from app import models, schemas


class RequestCRUD:

    @staticmethod
    async def get_all(
            db: AsyncSession,
            skip: int = 0,
            limit: int = 100
    ) -> List[models.Request]:
        query = select(models.Request).order_by(
            models.Request.scheduled_date
        ).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def get_by_id(db: AsyncSession, request_id: int) -> Optional[models.Request]:
        query = select(models.Request).where(models.Request.id == request_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def create(
            db: AsyncSession,
            request_data: schemas.RequestCreate
    ) -> models.Request:
        db_request = models.Request(**request_data.model_dump())
        db.add(db_request)
        await db.commit()
        await db.refresh(db_request)
        return db_request

    @staticmethod
    async def update(
            db: AsyncSession,
            request_id: int,
            update_data: schemas.RequestUpdate
    ) -> Optional[models.Request]:
        query = (
            update(models.Request)
            .where(models.Request.id == request_id)
            .values(**update_data.model_dump(exclude_unset=True))
            .returning(models.Request)
        )
        result = await db.execute(query)
        await db.commit()
        return result.scalar_one_or_none()

    @staticmethod
    async def reschedule(
            db: AsyncSession,
            request_id: int,
            new_date: datetime
    ) -> Optional[models.Request]:
        query = (
            update(models.Request)
            .where(models.Request.id == request_id)
            .values(scheduled_date=new_date)
            .returning(models.Request)
        )
        result = await db.execute(query)
        await db.commit()
        return result.scalar_one_or_none()

    @staticmethod
    async def delete(db: AsyncSession, request_id: int) -> bool:
        query = delete(models.Request).where(models.Request.id == request_id)
        result = await db.execute(query)
        await db.commit()
        return result.rowcount > 0

    @staticmethod
    async def get_by_date_range(
            db: AsyncSession,
            start_date: datetime,
            end_date: datetime
    ) -> List[models.Request]:
        query = select(models.Request).where(
            models.Request.scheduled_date.between(start_date, end_date)
        ).order_by(models.Request.scheduled_date)
        result = await db.execute(query)
        return result.scalars().all()