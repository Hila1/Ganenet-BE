"""
Unit tests for children module.
"""
import pytest
from datetime import date
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.children.models import Child, ChildStatus, ChildGender, ChildLog, ChildLogCategory
from app.modules.children.service import ChildService, ChildLogService
from app.modules.children.schemas import ChildCreate, ChildUpdate, ChildLogCreate, ChildLogUpdate


@pytest.mark.asyncio
async def test_create_child(db_session: AsyncSession):
    """Test creating a child."""
    child_data = ChildCreate(
        name="Test Child",
        birth_date=date(2020, 1, 1),
        gender=ChildGender.MALE,
        parent1_name="Parent 1",
        parent1_phone="0501234567",
        status=ChildStatus.ACTIVE
    )
    
    child = await ChildService.create_child(db_session, child_data)
    
    assert child.id is not None
    assert child.name == "Test Child"
    assert child.birth_date == date(2020, 1, 1)
    assert child.gender == ChildGender.MALE
    assert child.parent1_name == "Parent 1"
    assert child.status == ChildStatus.ACTIVE


@pytest.mark.asyncio
async def test_get_child_by_id(db_session: AsyncSession):
    """Test getting a child by ID."""
    child_data = ChildCreate(
        name="Test Child",
        birth_date=date(2020, 1, 1),
        gender=ChildGender.FEMALE
    )
    
    created_child = await ChildService.create_child(db_session, child_data)
    retrieved_child = await ChildService.get_child_by_id(db_session, created_child.id)
    
    assert retrieved_child is not None
    assert retrieved_child.id == created_child.id
    assert retrieved_child.name == "Test Child"


@pytest.mark.asyncio
async def test_get_all_children(db_session: AsyncSession):
    """Test getting all children with pagination."""
    # Create multiple children
    for i in range(5):
        child_data = ChildCreate(
            name=f"Child {i}",
            birth_date=date(2020, i + 1, 1),
            gender=ChildGender.MALE
        )
        await ChildService.create_child(db_session, child_data)
    
    children, total = await ChildService.get_all_children(db_session, skip=0, limit=10)
    
    assert len(children) == 5
    assert total == 5


@pytest.mark.asyncio
async def test_get_all_children_with_filter(db_session: AsyncSession):
    """Test getting children with status filter."""
    # Create active and inactive children
    active_child = ChildCreate(
        name="Active Child",
        birth_date=date(2020, 1, 1),
        gender=ChildGender.MALE,
        status=ChildStatus.ACTIVE
    )
    await ChildService.create_child(db_session, active_child)
    
    inactive_child = ChildCreate(
        name="Inactive Child",
        birth_date=date(2020, 2, 1),
        gender=ChildGender.FEMALE,
        status=ChildStatus.INACTIVE
    )
    await ChildService.create_child(db_session, inactive_child)
    
    # Filter by active status
    children, total = await ChildService.get_all_children(
        db_session,
        skip=0,
        limit=10,
        status=ChildStatus.ACTIVE.value
    )
    
    assert total == 1
    assert children[0].status == ChildStatus.ACTIVE


@pytest.mark.asyncio
async def test_get_all_children_with_search(db_session: AsyncSession):
    """Test getting children with search."""
    child1 = ChildCreate(
        name="Alice",
        birth_date=date(2020, 1, 1),
        gender=ChildGender.FEMALE
    )
    await ChildService.create_child(db_session, child1)
    
    child2 = ChildCreate(
        name="Bob",
        birth_date=date(2020, 2, 1),
        gender=ChildGender.MALE
    )
    await ChildService.create_child(db_session, child2)
    
    children, total = await ChildService.get_all_children(
        db_session,
        skip=0,
        limit=10,
        search="Alice"
    )
    
    assert total == 1
    assert children[0].name == "Alice"


@pytest.mark.asyncio
async def test_update_child(db_session: AsyncSession):
    """Test updating a child."""
    child_data = ChildCreate(
        name="Original Name",
        birth_date=date(2020, 1, 1),
        gender=ChildGender.MALE
    )
    
    child = await ChildService.create_child(db_session, child_data)
    
    update_data = ChildUpdate(name="Updated Name", number_of_siblings=2)
    updated_child = await ChildService.update_child(db_session, child.id, update_data)
    
    assert updated_child is not None
    assert updated_child.name == "Updated Name"
    assert updated_child.number_of_siblings == 2
    assert updated_child.birth_date == date(2020, 1, 1)  # Unchanged


@pytest.mark.asyncio
async def test_delete_child(db_session: AsyncSession):
    """Test deleting a child."""
    child_data = ChildCreate(
        name="To Delete",
        birth_date=date(2020, 1, 1),
        gender=ChildGender.MALE
    )
    
    child = await ChildService.create_child(db_session, child_data)
    deleted = await ChildService.delete_child(db_session, child.id)
    
    assert deleted is True
    
    # Verify it's deleted
    retrieved = await ChildService.get_child_by_id(db_session, child.id)
    assert retrieved is None


@pytest.mark.asyncio
async def test_delete_nonexistent_child(db_session: AsyncSession):
    """Test deleting a non-existent child."""
    deleted = await ChildService.delete_child(db_session, 99999)
    assert deleted is False


@pytest.mark.asyncio
async def test_create_child_log(db_session: AsyncSession):
    """Test creating a child log."""
    # Create a child first
    child_data = ChildCreate(
        name="Test Child",
        birth_date=date(2020, 1, 1),
        gender=ChildGender.MALE
    )
    child = await ChildService.create_child(db_session, child_data)
    
    # Create a log
    log_data = ChildLogCreate(
        child_id=child.id,
        date=date(2024, 1, 15),
        hour="10:00",
        category=ChildLogCategory.SOCIAL,
        note="Child played well with others",
        staff_member="Teacher Name"
    )
    
    log = await ChildLogService.create_log(db_session, log_data)
    
    assert log.id is not None
    assert log.child_id == child.id
    assert log.date == date(2024, 1, 15)
    assert log.category == ChildLogCategory.SOCIAL
    assert log.note == "Child played well with others"


@pytest.mark.asyncio
async def test_get_logs_by_child(db_session: AsyncSession):
    """Test getting logs for a child."""
    # Create a child
    child_data = ChildCreate(
        name="Test Child",
        birth_date=date(2020, 1, 1),
        gender=ChildGender.MALE
    )
    child = await ChildService.create_child(db_session, child_data)
    
    # Create multiple logs
    for i in range(3):
        log_data = ChildLogCreate(
            child_id=child.id,
            date=date(2024, 1, 15 + i),
            category=ChildLogCategory.SOCIAL,
            note=f"Log {i}"
        )
        await ChildLogService.create_log(db_session, log_data)
    
    logs, total = await ChildLogService.get_logs_by_child(db_session, child.id)
    
    assert total == 3
    assert len(logs) == 3


@pytest.mark.asyncio
async def test_update_child_log(db_session: AsyncSession):
    """Test updating a child log."""
    # Create child and log
    child_data = ChildCreate(
        name="Test Child",
        birth_date=date(2020, 1, 1),
        gender=ChildGender.MALE
    )
    child = await ChildService.create_child(db_session, child_data)
    
    log_data = ChildLogCreate(
        child_id=child.id,
        date=date(2024, 1, 15),
        category=ChildLogCategory.SOCIAL,
        note="Original note"
    )
    log = await ChildLogService.create_log(db_session, log_data)
    
    # Update log
    update_data = ChildLogUpdate(note="Updated note")
    updated_log = await ChildLogService.update_log(db_session, log.id, update_data)
    
    assert updated_log is not None
    assert updated_log.note == "Updated note"
    assert updated_log.date == date(2024, 1, 15)  # Unchanged


@pytest.mark.asyncio
async def test_delete_child_log(db_session: AsyncSession):
    """Test deleting a child log."""
    # Create child and log
    child_data = ChildCreate(
        name="Test Child",
        birth_date=date(2020, 1, 1),
        gender=ChildGender.MALE
    )
    child = await ChildService.create_child(db_session, child_data)
    
    log_data = ChildLogCreate(
        child_id=child.id,
        date=date(2024, 1, 15),
        category=ChildLogCategory.SOCIAL,
        note="To delete"
    )
    log = await ChildLogService.create_log(db_session, log_data)
    
    deleted = await ChildLogService.delete_log(db_session, log.id)
    assert deleted is True
    
    # Verify it's deleted
    retrieved = await ChildLogService.get_log_by_id(db_session, log.id)
    assert retrieved is None

