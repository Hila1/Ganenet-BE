"""
Children service layer.
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload
from typing import List, Optional
from app.modules.children.models import Child, ChildLog
from app.modules.children.schemas import ChildCreate, ChildUpdate, ChildLogCreate, ChildLogUpdate

class ChildService:
    """Service for child operations."""
    
    @staticmethod
    async def create_child(session: AsyncSession, child_data: ChildCreate) -> Child:
        """
        Create a new child.
        
        Args:
            session: Database session
            child_data: Child creation data
            
        Returns:
            Created child
        """
        child = Child(**child_data.model_dump())
        session.add(child)
        await session.commit()
        await session.refresh(child)
        return child
    
    @staticmethod
    async def get_child_by_id(session: AsyncSession, child_id: int) -> Optional[Child]:
        """
        Get child by ID.
        
        Args:
            session: Database session
            child_id: Child ID
            
        Returns:
            Child or None
        """
        stmt = select(Child).where(Child.id == child_id)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_child_with_logs(session: AsyncSession, child_id: int) -> Optional[Child]:
        """
        Get child with logs.
        
        Args:
            session: Database session
            child_id: Child ID
            
        Returns:
            Child with logs or None
        """
        stmt = select(Child).options(selectinload(Child.logs)).where(Child.id == child_id)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_all_children(
        session: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None,
        search: Optional[str] = None
    ) -> tuple[List[Child], int]:
        """
        Get all children with pagination and filters.
        
        Args:
            session: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            status: Filter by status
            search: Search term for name
            
        Returns:
            Tuple of (children list, total count)
        """
        # Build query
        stmt = select(Child)
        count_stmt = select(func.count(Child.id))
        
        # Apply filters
        if status:
            stmt = stmt.where(Child.status == status)
            count_stmt = count_stmt.where(Child.status == status)
        
        if search:
            search_pattern = f"%{search}%"
            stmt = stmt.where(Child.name.like(search_pattern))
            count_stmt = count_stmt.where(Child.name.like(search_pattern))
        
        # Get total count
        total_result = await session.execute(count_stmt)
        total = total_result.scalar()
        
        # Apply pagination and ordering
        stmt = stmt.order_by(Child.name).offset(skip).limit(limit)
        
        result = await session.execute(stmt)
        children = result.scalars().all()
        
        return list(children), total
    
    @staticmethod
    async def update_child(
        session: AsyncSession,
        child_id: int,
        child_data: ChildUpdate
    ) -> Optional[Child]:
        """
        Update a child.
        
        Args:
            session: Database session
            child_id: Child ID
            child_data: Update data
            
        Returns:
            Updated child or None if not found
        """
        child = await ChildService.get_child_by_id(session, child_id)
        if not child:
            return None
        
        update_data = child_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(child, field, value)
        
        await session.commit()
        await session.refresh(child)
        return child
    
    @staticmethod
    async def delete_child(session: AsyncSession, child_id: int) -> bool:
        """
        Delete a child.
        
        Args:
            session: Database session
            child_id: Child ID
            
        Returns:
            True if deleted, False if not found
        """
        child = await ChildService.get_child_by_id(session, child_id)
        if not child:
            return False
        
        await session.delete(child)
        await session.commit()
        return True


class ChildLogService:
    """Service for child log operations."""
    
    @staticmethod
    async def create_log(session: AsyncSession, log_data: ChildLogCreate) -> ChildLog:
        """
        Create a new child log.
        
        Args:
            session: Database session
            log_data: Log creation data
            
        Returns:
            Created log
        """
        log = ChildLog(**log_data.model_dump())
        session.add(log)
        await session.commit()
        await session.refresh(log)
        return log
    
    @staticmethod
    async def get_log_by_id(session: AsyncSession, log_id: int) -> Optional[ChildLog]:
        """Get log by ID."""
        stmt = select(ChildLog).where(ChildLog.id == log_id)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_logs_by_child(
        session: AsyncSession,
        child_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[List[ChildLog], int]:
        """
        Get logs for a child.
        
        Args:
            session: Database session
            child_id: Child ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            Tuple of (logs list, total count)
        """
        stmt = select(ChildLog).where(ChildLog.child_id == child_id)
        count_stmt = select(func.count(ChildLog.id)).where(ChildLog.child_id == child_id)
        
        total_result = await session.execute(count_stmt)
        total = total_result.scalar()
        
        stmt = stmt.order_by(ChildLog.date.desc(), ChildLog.hour).offset(skip).limit(limit)
        result = await session.execute(stmt)
        logs = result.scalars().all()
        
        return list(logs), total
    
    @staticmethod
    async def update_log(
        session: AsyncSession,
        log_id: int,
        log_data: ChildLogUpdate
    ) -> Optional[ChildLog]:
        """Update a log."""
        log = await ChildLogService.get_log_by_id(session, log_id)
        if not log:
            return None
        
        update_data = log_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(log, field, value)
        
        await session.commit()
        await session.refresh(log)
        return log
    
    @staticmethod
    async def delete_log(session: AsyncSession, log_id: int) -> bool:
        """Delete a log."""
        log = await ChildLogService.get_log_by_id(session, log_id)
        if not log:
            return False
        
        await session.delete(log)
        await session.commit()
        return True

