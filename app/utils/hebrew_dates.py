"""
Hebrew date conversion utilities.
"""
from datetime import date, datetime
from typing import Optional
from hijri_converter import convert


def gregorian_to_hebrew(gregorian_date: date) -> str:
    """
    Convert Gregorian date to Hebrew date string.
    
    Args:
        gregorian_date: Gregorian date object
        
    Returns:
        Hebrew date string in format "DD/MM/YYYY"
    """
    try:
        # Convert to Hebrew calendar
        hebrew = convert.Gregorian(
            gregorian_date.year,
            gregorian_date.month,
            gregorian_date.day
        ).to_hebrew()
        
        return f"{hebrew.day:02d}/{hebrew.month:02d}/{hebrew.year}"
    except Exception as e:
        # Fallback to Gregorian if conversion fails
        return gregorian_date.strftime("%d/%m/%Y")


def hebrew_to_gregorian(hebrew_date_str: str) -> Optional[date]:
    """
    Convert Hebrew date string to Gregorian date.
    
    Args:
        hebrew_date_str: Hebrew date string in format "DD/MM/YYYY"
        
    Returns:
        Gregorian date object or None if conversion fails
    """
    try:
        parts = hebrew_date_str.split("/")
        if len(parts) != 3:
            return None
            
        day, month, year = map(int, parts)
        gregorian = convert.Hebrew(year, month, day).to_gregorian()
        
        return date(gregorian.year, gregorian.month, gregorian.day)
    except Exception:
        return None


def format_date_for_display(date_obj: date, use_hebrew: bool = False) -> str:
    """
    Format date for display based on Hebrew date setting.
    
    Args:
        date_obj: Date object to format
        use_hebrew: Whether to use Hebrew calendar
        
    Returns:
        Formatted date string
    """
    if use_hebrew:
        return gregorian_to_hebrew(date_obj)
    else:
        return date_obj.strftime("%d/%m/%Y")


def parse_date_string(date_str: str, use_hebrew: bool = False) -> Optional[date]:
    """
    Parse date string to date object.
    
    Args:
        date_str: Date string
        use_hebrew: Whether the string is in Hebrew format
        
    Returns:
        Date object or None if parsing fails
    """
    if use_hebrew:
        return hebrew_to_gregorian(date_str)
    else:
        try:
            # Try common formats
            for fmt in ["%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"]:
                try:
                    return datetime.strptime(date_str, fmt).date()
                except ValueError:
                    continue
            return None
        except Exception:
            return None

