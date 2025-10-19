"""
Utility functions for the Stock Agent system.
Provides validation, data processing, and helper functions.
"""
import re
from typing import List, Dict, Any, Optional
from datetime import datetime, date
import json


def validate_stock_symbol(symbol: str) -> bool:
    """
    Validate stock symbol format.
    
    Args:
        symbol: Stock ticker symbol
        
    Returns:
        True if valid, False otherwise
    """
    if not symbol or not isinstance(symbol, str):
        return False
    
    # Basic validation: 1-5 uppercase letters/numbers
    pattern = r'^[A-Z0-9]{1,5}$'
    return bool(re.match(pattern, symbol.upper()))


def validate_email(email: str) -> bool:
    """
    Validate email format.
    
    Args:
        email: Email address
        
    Returns:
        True if valid, False otherwise
    """
    if not email or not isinstance(email, str):
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone_number(phone: str) -> bool:
    """
    Validate phone number format.
    
    Args:
        phone: Phone number
        
    Returns:
        True if valid, False otherwise
    """
    if not phone or not isinstance(phone, str):
        return False
    
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    
    # Check if it's a valid length (10-15 digits)
    return 10 <= len(digits_only) <= 15


def validate_age(age: int) -> bool:
    """
    Validate age range.
    
    Args:
        age: Age in years
        
    Returns:
        True if valid, False otherwise
    """
    return isinstance(age, int) and 18 <= age <= 100


def validate_income(income: float) -> bool:
    """
    Validate income amount.
    
    Args:
        income: Annual income
        
    Returns:
        True if valid, False otherwise
    """
    return isinstance(income, (int, float)) and income > 0


def validate_portfolio_value(value: float) -> bool:
    """
    Validate portfolio value.
    
    Args:
        value: Portfolio value
        
    Returns:
        True if valid, False otherwise
    """
    return isinstance(value, (int, float)) and value >= 0


def validate_time_horizon(years: int) -> bool:
    """
    Validate investment time horizon.
    
    Args:
        years: Time horizon in years
        
    Returns:
        True if valid, False otherwise
    """
    return isinstance(years, int) and 1 <= years <= 50


def validate_confidence_level(confidence: float) -> bool:
    """
    Validate confidence level.
    
    Args:
        confidence: Confidence level (0-1)
        
    Returns:
        True if valid, False otherwise
    """
    return isinstance(confidence, (int, float)) and 0 <= confidence <= 1


def validate_risk_tolerance_change(change: float) -> bool:
    """
    Validate risk tolerance change.
    
    Args:
        change: Risk tolerance change (-1 to 1)
        
    Returns:
        True if valid, False otherwise
    """
    return isinstance(change, (int, float)) and -1 <= change <= 1


def sanitize_input(text: str, max_length: int = 1000) -> str:
    """
    Sanitize user input text.
    
    Args:
        text: Input text
        max_length: Maximum allowed length
        
    Returns:
        Sanitized text
    """
    if not text or not isinstance(text, str):
        return ""
    
    # Remove potentially dangerous characters
    sanitized = re.sub(r'[<>"\']', '', text)
    
    # Truncate if too long
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized.strip()


def format_currency(amount: float, currency: str = "USD") -> str:
    """
    Format currency amount.
    
    Args:
        amount: Amount to format
        currency: Currency code
        
    Returns:
        Formatted currency string
    """
    if currency == "USD":
        return f"${amount:,.2f}"
    else:
        return f"{amount:,.2f} {currency}"


def format_percentage(value: float, decimals: int = 1) -> str:
    """
    Format percentage value.
    
    Args:
        value: Value to format (0-1)
        decimals: Number of decimal places
        
    Returns:
        Formatted percentage string
    """
    return f"{value * 100:.{decimals}f}%"


def calculate_age_from_birthdate(birthdate: date) -> int:
    """
    Calculate age from birthdate.
    
    Args:
        birthdate: Date of birth
        
    Returns:
        Age in years
    """
    today = date.today()
    return today.year - birthdate.year - ((today.month, today.day) < (birthdate.month, birthdate.day))


def validate_json_file(file_path: str) -> bool:
    """
    Validate JSON file format.
    
    Args:
        file_path: Path to JSON file
        
    Returns:
        True if valid JSON, False otherwise
    """
    try:
        with open(file_path, 'r') as f:
            json.load(f)
        return True
    except (json.JSONDecodeError, FileNotFoundError):
        return False


def backup_json_file(file_path: str) -> Optional[str]:
    """
    Create a backup of a JSON file.
    
    Args:
        file_path: Path to JSON file
        
    Returns:
        Path to backup file or None if failed
    """
    try:
        import shutil
        from pathlib import Path
        
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = file_path_obj.parent / f"{file_path_obj.stem}_backup_{timestamp}{file_path_obj.suffix}"
        
        shutil.copy2(file_path, backup_path)
        return str(backup_path)
        
    except Exception:
        return None


def calculate_portfolio_metrics(holdings: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Calculate basic portfolio metrics from holdings data.
    
    Args:
        holdings: List of stock holdings
        
    Returns:
        Dictionary of portfolio metrics
    """
    if not holdings:
        return {
            "total_value": 0,
            "num_holdings": 0,
            "sector_diversification": {},
            "largest_holding_weight": 0,
            "average_position_size": 0
        }
    
    total_value = 0
    sector_weights = {}
    position_sizes = []
    
    for holding in holdings:
        shares = holding.get('shares', 0)
        current_price = holding.get('current_price', holding.get('purchase_price', 0))
        sector = holding.get('sector')
        
        position_value = shares * current_price
        total_value += position_value
        position_sizes.append(position_value)
        
        if sector:
            sector_weights[sector] = sector_weights.get(sector, 0) + position_value
    
    # Calculate weights
    for sector in sector_weights:
        sector_weights[sector] = sector_weights[sector] / total_value if total_value > 0 else 0
    
    largest_holding_weight = max(position_sizes) / total_value if total_value > 0 else 0
    average_position_size = sum(position_sizes) / len(position_sizes) if position_sizes else 0
    
    return {
        "total_value": total_value,
        "num_holdings": len(holdings),
        "sector_diversification": sector_weights,
        "largest_holding_weight": largest_holding_weight,
        "average_position_size": average_position_size
    }


def validate_portfolio_constraints(constraints: Dict[str, Any]) -> List[str]:
    """
    Validate portfolio constraints and return any issues.
    
    Args:
        constraints: Portfolio constraints dictionary
        
    Returns:
        List of validation issues (empty if valid)
    """
    issues = []
    
    # Validate max_single_stock_weight
    max_weight = constraints.get('max_single_stock_weight', 0.1)
    if not isinstance(max_weight, (int, float)) or not 0 <= max_weight <= 1:
        issues.append("max_single_stock_weight must be between 0 and 1")
    
    # Validate min_diversification_stocks
    min_stocks = constraints.get('min_diversification_stocks', 5)
    if not isinstance(min_stocks, int) or min_stocks < 1:
        issues.append("min_diversification_stocks must be a positive integer")
    
    # Validate max_sector_weight
    max_sector_weight = constraints.get('max_sector_weight', 0.3)
    if not isinstance(max_sector_weight, (int, float)) or not 0 <= max_sector_weight <= 1:
        issues.append("max_sector_weight must be between 0 and 1")
    
    # Validate exclude_sectors
    exclude_sectors = constraints.get('exclude_sectors', [])
    if not isinstance(exclude_sectors, list):
        issues.append("exclude_sectors must be a list")
    
    # Validate exclude_stocks
    exclude_stocks = constraints.get('exclude_stocks', [])
    if not isinstance(exclude_stocks, list):
        issues.append("exclude_stocks must be a list")
    
    # Validate max_portfolio_volatility
    max_volatility = constraints.get('max_portfolio_volatility')
    if max_volatility is not None:
        if not isinstance(max_volatility, (int, float)) or max_volatility < 0:
            issues.append("max_portfolio_volatility must be a non-negative number")
    
    return issues


def generate_user_id(name: str, email: str) -> str:
    """
    Generate a unique user ID from name and email.
    
    Args:
        name: User's name
        email: User's email
        
    Returns:
        Generated user ID
    """
    # Clean and normalize inputs
    clean_name = re.sub(r'[^a-zA-Z0-9]', '', name.lower())
    clean_email = re.sub(r'[^a-zA-Z0-9]', '', email.lower())
    
    # Take first 3 chars of name and first 3 chars of email domain
    name_part = clean_name[:3] if clean_name else "usr"
    email_part = clean_email[:3] if clean_email else "eml"
    
    # Add timestamp for uniqueness
    timestamp = datetime.now().strftime("%m%d%H%M")
    
    return f"{name_part}{email_part}{timestamp}"


def log_error(error: Exception, context: str = "") -> None:
    """
    Log error with context information.
    
    Args:
        error: Exception object
        context: Additional context information
    """
    timestamp = datetime.now().isoformat()
    error_msg = f"[{timestamp}] ERROR: {str(error)}"
    if context:
        error_msg += f" | Context: {context}"
    
    print(error_msg)  # In a production system, this would use proper logging


def log_info(message: str, context: str = "") -> None:
    """
    Log info message with context.
    
    Args:
        message: Info message
        context: Additional context information
    """
    timestamp = datetime.now().isoformat()
    info_msg = f"[{timestamp}] INFO: {message}"
    if context:
        info_msg += f" | Context: {context}"
    
    print(info_msg)  # In a production system, this would use proper logging
