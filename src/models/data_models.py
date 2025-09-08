"""
Data models for the medical triage system.
Defines the core data structures used throughout the application.
"""

from dataclasses import dataclass
from typing import Dict, List, Any, Optional
from enum import Enum
from datetime import datetime


class UrgencyLevel(Enum):
    """Manchester Triage urgency levels"""
    RED = "red"           # Immediate (0 minutes)
    ORANGE = "orange"     # Very urgent (10 minutes)
    YELLOW = "yellow"     # Urgent (60 minutes)
    GREEN = "green"       # Standard (120 minutes)
    BLUE = "blue"         # Non-urgent (240 minutes)


class TriagePriority(Enum):
    """Triage priority levels"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class TriageState:
    """State object for LangGraph workflow"""
    patient_input: str = ""
    parsed_symptoms: Optional[Dict] = None
    triage_result: Optional[Dict] = None
    available_doctors: Optional[List] = None
    selected_doctor: Optional[Dict] = None
    appointment_booking: Optional[Dict] = None
    notifications_sent: Optional[List] = None


@dataclass
class Doctor:
    """Doctor information model"""
    id: str
    name: str
    specialty: str
    hospital: str
    location: Dict[str, float]  # {"lat": float, "lng": float}
    availability: List[str]
    consultation_fee: int
    rating: float
    languages: List[str]


@dataclass
class Hospital:
    """Hospital information model"""
    name: str
    emergency: bool
    cost: str  # "free", "paid", "low"
    location: Optional[Dict[str, float]] = None


@dataclass
class SymptomData:
    """Medical symptom information"""
    red_flags: List[str]
    differential_diagnosis: List[str]
    triage_priority: TriagePriority


@dataclass
class AppointmentBooking:
    """Appointment booking information"""
    booking_id: str
    doctor_id: str
    date: str
    time: str
    patient_name: str
    status: str
    created_at: datetime


@dataclass
class Notification:
    """Notification information"""
    notification_id: str
    recipient: str
    message: str
    channel: str  # "sms", "email", "push"
    sent_at: datetime
    status: str = "sent"


@dataclass
class TriageResult:
    """Triage assessment result"""
    urgency_level: UrgencyLevel
    condition: str
    red_flags: List[str]
    recommendation: str
    confidence_score: float = 0.0
    reasoning: str = ""


@dataclass
class ParsedSymptoms:
    """Parsed patient symptoms"""
    chief_complaint: str
    symptoms: List[str]
    severity: str  # "mild", "moderate", "severe"
    duration: str
    additional_notes: Optional[str] = None
