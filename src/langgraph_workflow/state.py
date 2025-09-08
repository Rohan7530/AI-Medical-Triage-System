"""
State management for LangGraph workflow.
Defines the state object and state transitions for the medical triage workflow.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from datetime import datetime


@dataclass
class TriageState:
    """State object for LangGraph workflow"""
    # Input data
    patient_input: str = ""
    patient_age: Optional[int] = None
    patient_location: Optional[str] = None
    
    # Processing data
    parsed_symptoms: Optional[Dict] = None
    triage_result: Optional[Dict] = None
    available_doctors: Optional[List] = None
    selected_doctor: Optional[Dict] = None
    appointment_booking: Optional[Dict] = None
    notifications_sent: Optional[List] = None
    
    # Workflow metadata
    workflow_start_time: datetime = field(default_factory=datetime.now)
    current_step: str = "initialized"
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    # Results
    final_recommendation: Optional[Dict] = None
    workflow_completed: bool = False
    
    def add_error(self, error: str):
        """Add an error to the state"""
        self.errors.append(f"{self.current_step}: {error}")
    
    def add_warning(self, warning: str):
        """Add a warning to the state"""
        self.warnings.append(f"{self.current_step}: {warning}")
    
    def update_step(self, step_name: str):
        """Update the current workflow step"""
        self.current_step = step_name
    
    def get_workflow_duration(self) -> float:
        """Get workflow duration in seconds"""
        return (datetime.now() - self.workflow_start_time).total_seconds()
    
    def is_high_urgency(self) -> bool:
        """Check if the triage result indicates high urgency"""
        if not self.triage_result:
            return False
        return self.triage_result.get("urgency_level") == "high"
    
    def has_red_flags(self) -> bool:
        """Check if any red flags were identified"""
        if not self.triage_result:
            return False
        red_flags = self.triage_result.get("red_flags", [])
        return len(red_flags) > 0
    
    def get_summary(self) -> Dict:
        """Get a summary of the current state"""
        return {
            "patient_input": self.patient_input,
            "current_step": self.current_step,
            "workflow_duration": self.get_workflow_duration(),
            "has_errors": len(self.errors) > 0,
            "has_warnings": len(self.warnings) > 0,
            "is_high_urgency": self.is_high_urgency(),
            "has_red_flags": self.has_red_flags(),
            "workflow_completed": self.workflow_completed
        }
