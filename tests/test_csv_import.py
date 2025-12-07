"""
Unit tests for CSV import module.
"""
import pytest
from datetime import date
from sqlalchemy.ext.asyncio import AsyncSession
from app.utils.csv_import import CSVImporter, CSVImportResult
from app.modules.children.models import Child
from app.modules.children.service import ChildService
from app.modules.children.schemas import ChildCreate, ChildGender


@pytest.mark.asyncio
async def test_validate_row_valid(db_session: AsyncSession):
    """Test validating a valid CSV row."""
    row = {
        "name": "Test Child",
        "birth_date": "2020-01-01",
        "gender": "male"
    }
    
    is_valid, errors = CSVImporter.validate_row(row, 1)
    
    assert is_valid is True
    assert len(errors) == 0


@pytest.mark.asyncio
async def test_validate_row_missing_required(db_session: AsyncSession):
    """Test validating a row with missing required fields."""
    row = {
        "name": "Test Child",
        # Missing birth_date and gender
    }
    
    is_valid, errors = CSVImporter.validate_row(row, 1)
    
    assert is_valid is False
    assert len(errors) == 2
    assert any("birth_date" in err for err in errors)
    assert any("gender" in err for err in errors)


@pytest.mark.asyncio
async def test_validate_row_invalid_date(db_session: AsyncSession):
    """Test validating a row with invalid date format."""
    row = {
        "name": "Test Child",
        "birth_date": "invalid-date",
        "gender": "male"
    }
    
    is_valid, errors = CSVImporter.validate_row(row, 1)
    
    assert is_valid is False
    assert any("birth_date" in err.lower() for err in errors)


@pytest.mark.asyncio
async def test_validate_row_invalid_gender(db_session: AsyncSession):
    """Test validating a row with invalid gender."""
    row = {
        "name": "Test Child",
        "birth_date": "2020-01-01",
        "gender": "invalid"
    }
    
    is_valid, errors = CSVImporter.validate_row(row, 1)
    
    assert is_valid is False
    assert any("gender" in err.lower() for err in errors)


@pytest.mark.asyncio
async def test_check_duplicate_exists(db_session: AsyncSession):
    """Test checking for duplicate child."""
    # Create a child
    child_data = ChildCreate(
        name="Test Child",
        birth_date=date(2020, 1, 1),
        gender=ChildGender.MALE
    )
    await ChildService.create_child(db_session, child_data)
    
    # Check for duplicate
    is_duplicate = await CSVImporter.check_duplicate(
        db_session,
        "Test Child",
        "2020-01-01"
    )
    
    assert is_duplicate is True


@pytest.mark.asyncio
async def test_check_duplicate_not_exists(db_session: AsyncSession):
    """Test checking for non-existent duplicate."""
    is_duplicate = await CSVImporter.check_duplicate(
        db_session,
        "New Child",
        "2020-01-01"
    )
    
    assert is_duplicate is False


@pytest.mark.asyncio
async def test_normalize_row(db_session: AsyncSession):
    """Test normalizing a CSV row."""
    row = {
        "name": "  Test Child  ",
        "birth_date": "2020-01-01",
        "gender": "male",
        "parent1_name": "  Parent 1  ",
        "number_of_siblings": "2",
        "status": "active"
    }
    
    normalized = CSVImporter.normalize_row(row)
    
    assert normalized["name"] == "Test Child"
    assert normalized["birth_date"] == date(2020, 1, 1)
    assert normalized["gender"] == "male"
    assert normalized["parent1_name"] == "Parent 1"
    assert normalized["number_of_siblings"] == 2
    assert normalized["status"] == "active"


@pytest.mark.asyncio
async def test_normalize_row_gender_variations(db_session: AsyncSession):
    """Test normalizing gender variations."""
    test_cases = [
        ("male", "male"),
        ("M", "male"),
        ("זכר", "male"),
        ("female", "female"),
        ("F", "female"),
        ("נקבה", "female"),
    ]
    
    for input_gender, expected in test_cases:
        row = {
            "name": "Test",
            "birth_date": "2020-01-01",
            "gender": input_gender
        }
        normalized = CSVImporter.normalize_row(row)
        assert normalized["gender"] == expected, f"Failed for input: {input_gender}"


@pytest.mark.asyncio
async def test_import_from_csv_success(db_session: AsyncSession):
    """Test successful CSV import."""
    csv_content = """name,birth_date,gender,parent1_name,parent1_phone
Child 1,2020-01-01,male,Parent 1,0501234567
Child 2,2020-02-01,female,Parent 2,0507654321"""
    
    result = await CSVImporter.import_from_csv(db_session, csv_content, skip_duplicates=True)
    
    assert result.success is True
    assert result.new_children_count == 2
    assert result.existing_children_count == 0
    assert len(result.errors) == 0


@pytest.mark.asyncio
async def test_import_from_csv_with_duplicates(db_session: AsyncSession):
    """Test CSV import with duplicate detection."""
    # Create an existing child
    child_data = ChildCreate(
        name="Existing Child",
        birth_date=date(2020, 1, 1),
        gender=ChildGender.MALE
    )
    await ChildService.create_child(db_session, child_data)
    
    csv_content = """name,birth_date,gender
Existing Child,2020-01-01,male
New Child,2020-02-01,female"""
    
    result = await CSVImporter.import_from_csv(db_session, csv_content, skip_duplicates=True)
    
    assert result.new_children_count == 1
    assert result.existing_children_count == 1
    assert len(result.errors) == 0


@pytest.mark.asyncio
async def test_import_from_csv_with_errors(db_session: AsyncSession):
    """Test CSV import with validation errors."""
    csv_content = """name,birth_date,gender
Valid Child,2020-01-01,male
Invalid Child,,male
Another Invalid,2020-01-01,invalid_gender"""
    
    result = await CSVImporter.import_from_csv(db_session, csv_content, skip_duplicates=True)
    
    assert result.new_children_count == 1
    assert len(result.errors) > 0
    # Should have errors for invalid rows
    assert any("Row 3" in err["message"] or "Row 4" in err["message"] for err in result.errors)


@pytest.mark.asyncio
async def test_import_from_csv_empty_file(db_session: AsyncSession):
    """Test importing an empty CSV file."""
    csv_content = """name,birth_date,gender"""
    
    result = await CSVImporter.import_from_csv(db_session, csv_content, skip_duplicates=True)
    
    assert result.success is False
    assert len(result.errors) > 0
    assert any("empty" in err["message"].lower() for err in result.errors)

