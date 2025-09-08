"""
Helper utilities for the medical triage system.
Contains common functions used across the application.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import re


def setup_logging(level: str = "INFO") -> logging.Logger:
    """Setup logging configuration for the application"""
    
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('medical_triage.log')
        ]
    )
    
    return logging.getLogger(__name__)


def validate_patient_input(patient_input: str) -> Dict[str, Any]:
    """
    Validate and clean patient input
    
    Args:
        patient_input: Raw patient input string
        
    Returns:
        Dictionary with validation results
    """
    
    if not patient_input or not patient_input.strip():
        return {
            "valid": False,
            "error": "Patient input cannot be empty",
            "cleaned_input": ""
        }
    
    # Clean the input
    cleaned_input = patient_input.strip()
    
    # Check for minimum length
    if len(cleaned_input) < 10:
        return {
            "valid": False,
            "error": "Patient input too short (minimum 10 characters)",
            "cleaned_input": cleaned_input
        }
    
    # Check for maximum length
    if len(cleaned_input) > 1000:
        return {
            "valid": False,
            "error": "Patient input too long (maximum 1000 characters)",
            "cleaned_input": cleaned_input[:1000]
        }
    
    return {
        "valid": True,
        "error": None,
        "cleaned_input": cleaned_input
    }


def extract_keywords(text: str, medical_terms: List[str]) -> List[str]:
    """
    Extract medical keywords from text
    
    Args:
        text: Input text to analyze
        medical_terms: List of medical terms to search for
        
    Returns:
        List of found medical keywords
    """
    
    text_lower = text.lower()
    found_terms = []
    
    for term in medical_terms:
        if term.lower() in text_lower:
            found_terms.append(term)
    
    return found_terms


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate distance between two coordinates using Haversine formula
    
    Args:
        lat1, lon1: First coordinate
        lat2, lon2: Second coordinate
        
    Returns:
        Distance in kilometers
    """
    
    import math
    
    # Convert to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    # Radius of earth in kilometers
    r = 6371
    
    return c * r


def format_appointment_time(date_str: str, time_str: str) -> str:
    """
    Format appointment date and time for display
    
    Args:
        date_str: Date in YYYY-MM-DD format
        time_str: Time in HH:MM format
        
    Returns:
        Formatted appointment time string
    """
    
    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        time_obj = datetime.strptime(time_str, "%H:%M")
        
        formatted_date = date_obj.strftime("%B %d, %Y")
        formatted_time = time_obj.strftime("%I:%M %p")
        
        return f"{formatted_date} at {formatted_time}"
    
    except ValueError:
        return f"{date_str} at {time_str}"


def generate_booking_id() -> str:
    """Generate a unique booking ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"BOOK_{timestamp}"


def generate_notification_id() -> str:
    """Generate a unique notification ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"NOTIF_{timestamp}"


def sanitize_phone_number(phone: str) -> str:
    """
    Sanitize and validate phone number
    
    Args:
        phone: Raw phone number string
        
    Returns:
        Sanitized phone number
    """
    
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    
    # Check if it's a valid Indian mobile number
    if len(digits_only) == 10 and digits_only.startswith(('6', '7', '8', '9')):
        return digits_only
    elif len(digits_only) == 12 and digits_only.startswith('91'):
        return digits_only[2:]  # Remove country code
    else:
        return "1234567890"  # Default fallback


def format_doctor_info(doctor: Dict) -> str:
    """
    Format doctor information for display
    
    Args:
        doctor: Doctor dictionary
        
    Returns:
        Formatted doctor information string
    """
    
    return f"""
    Dr. {doctor.get('name', 'Unknown')}
    Specialty: {doctor.get('specialty', 'General Medicine')}
    Hospital: {doctor.get('hospital', 'Unknown')}
    Rating: {doctor.get('rating', 'N/A')}/5.0
    Fee: ₹{doctor.get('consultation_fee', 'N/A')}
    Experience: {doctor.get('experience_years', 'N/A')} years
    Languages: {', '.join(doctor.get('languages', ['English']))}
    """


def format_triage_result(triage_result: Dict) -> str:
    """
    Format triage result for display
    
    Args:
        triage_result: Triage result dictionary
        
    Returns:
        Formatted triage result string
    """
    
    urgency_colors = {
        "high": "🔴 HIGH URGENCY",
        "medium": "🟡 MEDIUM URGENCY", 
        "low": "🟢 LOW URGENCY"
    }
    
    urgency_display = urgency_colors.get(
        triage_result.get("urgency_level", "medium"), 
        "🟡 MEDIUM URGENCY"
    )
    
    return f"""
    {urgency_display}
    Condition: {triage_result.get('condition', 'General symptoms')}
    Recommendation: {triage_result.get('recommendation', 'Scheduled care')}
    Confidence: {triage_result.get('confidence_score', 0.0):.1%}
    Reasoning: {triage_result.get('reasoning', 'No reasoning provided')}
    """


def save_workflow_result(result: Dict, filename: str = None) -> str:
    """
    Save workflow result to file
    
    Args:
        result: Workflow result dictionary
        filename: Optional filename (auto-generated if not provided)
        
    Returns:
        Filename where result was saved
    """
    
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"triage_result_{timestamp}.json"
    
    with open(filename, 'w') as f:
        json.dump(result, f, indent=2, default=str)
    
    return filename


def load_workflow_result(filename: str) -> Dict:
    """
    Load workflow result from file
    
    Args:
        filename: Filename to load
        
    Returns:
        Workflow result dictionary
    """
    
    with open(filename, 'r') as f:
        return json.load(f)


def validate_doctor_data(doctor: Dict) -> Dict[str, Any]:
    """
    Validate doctor data structure
    
    Args:
        doctor: Doctor dictionary
        
    Returns:
        Validation result dictionary
    """
    
    required_fields = ['id', 'name', 'specialty', 'hospital', 'consultation_fee', 'rating']
    missing_fields = []
    
    for field in required_fields:
        if field not in doctor or doctor[field] is None:
            missing_fields.append(field)
    
    if missing_fields:
        return {
            "valid": False,
            "error": f"Missing required fields: {', '.join(missing_fields)}"
        }
    
    # Validate rating
    if not isinstance(doctor['rating'], (int, float)) or not (0 <= doctor['rating'] <= 5):
        return {
            "valid": False,
            "error": "Rating must be a number between 0 and 5"
        }
    
    # Validate consultation fee
    if not isinstance(doctor['consultation_fee'], (int, float)) or doctor['consultation_fee'] < 0:
        return {
            "valid": False,
            "error": "Consultation fee must be a positive number"
        }
    
    return {
        "valid": True,
        "error": None
    }
