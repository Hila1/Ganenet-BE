"""
CSV import module for bulk children creation.
"""
import csv
import io
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import logging

from app.modules.children.models import Child
from app.modules.children.schemas import ChildCreate

logger = logging.getLogger(__name__)


class CSVImportResult:
    """Result of CSV import operation."""
    
    def __init__(self):
        self.new_children_count: int = 0
        self.existing_children_count: int = 0
        self.errors: List[Dict[str, Any]] = []
        self.success: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "new_children_count": self.new_children_count,
            "existing_children_count": self.existing_children_count,
            "errors": self.errors,
            "success": self.success,
            "total_processed": self.new_children_count + self.existing_children_count + len(self.errors)
        }


class CSVImporter:
    """CSV import handler for children."""
    
    REQUIRED_FIELDS = ["name", "birth_date", "gender"]
    OPTIONAL_FIELDS = [
        "parent1_name", "parent1_phone", "parent2_name", "parent2_phone",
        "address", "number_of_siblings", "notes", "status"
    ]
    
    @staticmethod
    def validate_row(row: Dict[str, str], row_number: int) -> Tuple[bool, List[str]]:
        """
        Validate a CSV row.
        
        Args:
            row: Dictionary of row data
            row_number: Row number for error reporting
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Check required fields
        for field in CSVImporter.REQUIRED_FIELDS:
            if not row.get(field) or not row[field].strip():
                errors.append(f"Row {row_number}: Missing required field '{field}'")
        
        # Validate birth_date format
        if row.get("birth_date"):
            try:
                datetime.strptime(row["birth_date"].strip(), "%Y-%m-%d")
            except ValueError:
                try:
                    datetime.strptime(row["birth_date"].strip(), "%d/%m/%Y")
                except ValueError:
                    errors.append(f"Row {row_number}: Invalid birth_date format. Use YYYY-MM-DD or DD/MM/YYYY")
        
        # Validate gender
        if row.get("gender"):
            gender = row["gender"].strip().lower()
            if gender not in ["male", "female", "m", "f", "זכר", "נקבה"]:
                errors.append(f"Row {row_number}: Invalid gender. Use: male/female/m/f/זכר/נקבה")
        
        # Validate number_of_siblings if provided
        if row.get("number_of_siblings"):
            try:
                int(row["number_of_siblings"])
            except ValueError:
                errors.append(f"Row {row_number}: number_of_siblings must be a number")
        
        return len(errors) == 0, errors
    
    @staticmethod
    async def check_duplicate(
        session: AsyncSession,
        name: str,
        birth_date: str,
        parent1_phone: Optional[str] = None
    ) -> bool:
        """
        Check if a child with the same name and birth date already exists.
        
        Args:
            session: Database session
            name: Child name
            birth_date: Birth date string
            parent1_phone: Optional parent phone for additional check
            
        Returns:
            True if duplicate exists
        """
        try:
            # Parse birth date
            try:
                birth_dt = datetime.strptime(birth_date.strip(), "%Y-%m-%d").date()
            except ValueError:
                birth_dt = datetime.strptime(birth_date.strip(), "%d/%m/%Y").date()
            
            # Check by name and birth date
            stmt = select(Child).where(
                Child.name == name.strip(),
                Child.birth_date == birth_dt
            )
            
            if parent1_phone:
                stmt = stmt.where(Child.parent1_phone == parent1_phone.strip())
            
            result = await session.execute(stmt)
            existing = result.scalar_one_or_none()
            
            return existing is not None
        except Exception as e:
            logger.error(f"Error checking duplicate: {e}")
            return False
    
    @staticmethod
    def normalize_row(row: Dict[str, str]) -> Dict[str, Any]:
        """
        Normalize and convert row data to proper types.
        
        Args:
            row: Raw row dictionary
            
        Returns:
            Normalized dictionary
        """
        normalized = {}
        
        # Required fields
        normalized["name"] = row.get("name", "").strip()
        
        # Parse birth date
        birth_date_str = row.get("birth_date", "").strip()
        try:
            normalized["birth_date"] = datetime.strptime(birth_date_str, "%Y-%m-%d").date()
        except ValueError:
            normalized["birth_date"] = datetime.strptime(birth_date_str, "%d/%m/%Y").date()
        
        # Normalize gender
        gender = row.get("gender", "").strip().lower()
        if gender in ["male", "m", "זכר"]:
            normalized["gender"] = "male"
        elif gender in ["female", "f", "נקבה"]:
            normalized["gender"] = "female"
        else:
            normalized["gender"] = gender
        
        # Optional fields
        normalized["parent1_name"] = row.get("parent1_name", "").strip() or None
        normalized["parent1_phone"] = row.get("parent1_phone", "").strip() or None
        normalized["parent2_name"] = row.get("parent2_name", "").strip() or None
        normalized["parent2_phone"] = row.get("parent2_phone", "").strip() or None
        normalized["address"] = row.get("address", "").strip() or None
        normalized["number_of_siblings"] = int(row.get("number_of_siblings", 0)) if row.get("number_of_siblings") else 0
        normalized["notes"] = row.get("notes", "").strip() or None
        normalized["status"] = row.get("status", "active").strip() or "active"
        
        return normalized
    
    @staticmethod
    async def import_from_csv(
        session: AsyncSession,
        csv_content: str,
        skip_duplicates: bool = True
    ) -> CSVImportResult:
        """
        Import children from CSV content.
        
        Args:
            session: Database session
            csv_content: CSV file content as string
            skip_duplicates: Whether to skip duplicate entries
            
        Returns:
            CSVImportResult with import statistics
        """
        result = CSVImportResult()
        
        try:
            # Parse CSV
            csv_file = io.StringIO(csv_content)
            reader = csv.DictReader(csv_file)
            
            rows = list(reader)
            
            if not rows:
                result.errors.append({"row": 0, "message": "CSV file is empty"})
                result.success = False
                return result
            
            # Process each row
            for idx, row in enumerate(rows, start=2):  # Start at 2 (1 is header)
                # Validate row
                is_valid, errors = CSVImporter.validate_row(row, idx)
                
                if not is_valid:
                    result.errors.extend([{"row": idx, "message": err} for err in errors])
                    continue
                
                # Normalize row
                try:
                    normalized = CSVImporter.normalize_row(row)
                except Exception as e:
                    result.errors.append({
                        "row": idx,
                        "message": f"Error normalizing row: {str(e)}"
                    })
                    continue
                
                # Check for duplicates
                if skip_duplicates:
                    is_duplicate = await CSVImporter.check_duplicate(
                        session,
                        normalized["name"],
                        row["birth_date"],
                        normalized.get("parent1_phone")
                    )
                    
                    if is_duplicate:
                        result.existing_children_count += 1
                        continue
                
                # Create child
                try:
                    child_data = ChildCreate(**normalized)
                    child = Child(**child_data.model_dump())
                    session.add(child)
                    result.new_children_count += 1
                except Exception as e:
                    result.errors.append({
                        "row": idx,
                        "message": f"Error creating child: {str(e)}"
                    })
            
            # Commit all changes
            if result.new_children_count > 0:
                await session.commit()
            
            result.success = len(result.errors) == 0 or result.new_children_count > 0
            
        except Exception as e:
            logger.error(f"Error importing CSV: {e}")
            result.errors.append({
                "row": 0,
                "message": f"Fatal error: {str(e)}"
            })
            result.success = False
            await session.rollback()
        
        return result

