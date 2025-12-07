"""
Children routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.database.connection import get_db
from app.auth.dependencies import get_current_active_user
from app.modules.children.service import ChildService, ChildLogService
from app.modules.children.schemas import (
    ChildCreate,
    ChildUpdate,
    ChildResponse,
    ChildListResponse,
    ChildLogCreate,
    ChildLogUpdate,
    ChildLogResponse,
    ChildWithLogsResponse
)
from app.utils.csv_import import CSVImporter
from app.auth.models import User

router = APIRouter(prefix="/children", tags=["children"])


@router.get("", response_model=ChildListResponse)
async def get_all_children(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all children with pagination and filters.
    """
    children, total = await ChildService.get_all_children(
        session=session,
        skip=skip,
        limit=limit,
        status=status,
        search=search
    )
    
    return ChildListResponse(
        children=[ChildResponse.model_validate(child) for child in children],
        total=total
    )


@router.get("/{child_id}", response_model=ChildResponse)
async def get_child(
    child_id: int,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get a single child by ID.
    """
    child = await ChildService.get_child_by_id(session, child_id)
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Child not found"
        )
    
    return ChildResponse.model_validate(child)


@router.post("", response_model=ChildResponse, status_code=status.HTTP_201_CREATED)
async def create_child(
    child_data: ChildCreate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a new child.
    """
    child = await ChildService.create_child(session, child_data)
    return ChildResponse.model_validate(child)


@router.put("/{child_id}", response_model=ChildResponse)
async def update_child(
    child_id: int,
    child_data: ChildUpdate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Update a child.
    """
    child = await ChildService.update_child(session, child_id, child_data)
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Child not found"
        )
    
    return ChildResponse.model_validate(child)


@router.delete("/{child_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_child(
    child_id: int,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete a child.
    """
    deleted = await ChildService.delete_child(session, child_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Child not found"
        )


@router.get("/{child_id}/logs", response_model=list[ChildLogResponse])
async def get_child_logs(
    child_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get logs for a child.
    """
    # Verify child exists
    child = await ChildService.get_child_by_id(session, child_id)
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Child not found"
        )
    
    logs, _ = await ChildLogService.get_logs_by_child(session, child_id, skip, limit)
    return [ChildLogResponse.model_validate(log) for log in logs]


@router.post("/{child_id}/logs", response_model=ChildLogResponse, status_code=status.HTTP_201_CREATED)
async def create_child_log(
    child_id: int,
    log_data: ChildLogCreate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a log for a child.
    """
    # Verify child exists
    child = await ChildService.get_child_by_id(session, child_id)
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Child not found"
        )
    
    # Set child_id from path
    log_data.child_id = child_id
    log = await ChildLogService.create_log(session, log_data)
    return ChildLogResponse.model_validate(log)


@router.post("/import_csv", status_code=status.HTTP_200_OK)
async def import_children_csv(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Import children from CSV file.
    Note: This endpoint is protected but can be made public if needed.
    """
    # Read file content
    content = await file.read()
    csv_content = content.decode("utf-8")
    
    # Import
    result = await CSVImporter.import_from_csv(session, csv_content, skip_duplicates=True)
    
    return result.to_dict()

