"""
LangGraph workflow implementation for medical triage.
This module creates and manages the complete triage workflow using LangGraph.
"""

from langgraph.graph import StateGraph, END
from .state import TriageState
from .nodes import WorkflowNodes


class MedicalTriageLangGraph:
    """
    LangGraph workflow that uses MCP server for medical operations
    """
    
    def __init__(self):
        self.nodes = WorkflowNodes()
        
        # Create LangGraph workflow
        self.workflow = self.create_workflow()
    
    def create_workflow(self) -> StateGraph:
        """Create the medical triage workflow using LangGraph"""
        
        workflow = StateGraph(TriageState)
        
        # Add nodes (each node represents a step in the process)
        workflow.add_node("parse_symptoms", self.nodes.parse_symptoms_node)
        workflow.add_node("assess_triage", self.nodes.assess_triage_node)  
        workflow.add_node("find_doctors", self.nodes.find_doctors_node)
        workflow.add_node("book_appointment", self.nodes.book_appointment_node)
        workflow.add_node("send_notifications", self.nodes.send_notifications_node)
        
        # Add edges (workflow transitions)
        workflow.add_edge("parse_symptoms", "assess_triage")
        workflow.add_edge("assess_triage", "find_doctors") 
        workflow.add_edge("find_doctors", "book_appointment")
        workflow.add_edge("book_appointment", "send_notifications")
        workflow.add_edge("send_notifications", END)
        
        # Set entry point
        workflow.set_entry_point("parse_symptoms")
        
        return workflow.compile()
    
    async def process_patient_request(self, 
                                    patient_input: str,
                                    patient_age: int = None,
                                    patient_location: str = None) -> dict:
        """
        Main interface: Process complete patient triage workflow
        
        Args:
            patient_input: Patient's description of symptoms
            patient_age: Patient's age (optional)
            patient_location: Patient's location (optional)
            
        Returns:
            Dictionary containing complete triage results
        """
        
        # Initialize state
        initial_state = TriageState(
            patient_input=patient_input,
            patient_age=patient_age,
            patient_location=patient_location
        )
        
        # Execute workflow
        final_state = await self.workflow.ainvoke(initial_state)
        
        # Handle both dict and TriageState object returns
        if isinstance(final_state, dict):
            # LangGraph returned a dictionary
            return {
                "patient_input": final_state.get("patient_input", ""),
                "patient_age": final_state.get("patient_age"),
                "patient_location": final_state.get("patient_location"),
                "parsed_symptoms": final_state.get("parsed_symptoms"),
                "triage_assessment": final_state.get("triage_result"),
                "recommended_doctors": final_state.get("available_doctors"),
                "selected_doctor": final_state.get("selected_doctor"),
                "appointment_booking": final_state.get("appointment_booking"),
                "notifications": final_state.get("notifications_sent"),
                "workflow_metadata": {
                    "duration_seconds": final_state.get("workflow_start_time", 0),
                    "current_step": final_state.get("current_step", "completed"),
                    "completed": final_state.get("workflow_completed", True),
                    "errors": final_state.get("errors", []),
                    "warnings": final_state.get("warnings", [])
                },
                "summary": {
                    "patient_input": final_state.get("patient_input", ""),
                    "current_step": final_state.get("current_step", "completed"),
                    "workflow_duration": 0,
                    "has_errors": len(final_state.get("errors", [])) > 0,
                    "has_warnings": len(final_state.get("warnings", [])) > 0,
                    "is_high_urgency": final_state.get("triage_result", {}).get("urgency_level") == "high",
                    "has_red_flags": len(final_state.get("triage_result", {}).get("red_flags", [])) > 0,
                    "workflow_completed": final_state.get("workflow_completed", True)
                }
            }
        else:
            # LangGraph returned a TriageState object
            return {
                "patient_input": final_state.patient_input,
                "patient_age": final_state.patient_age,
                "patient_location": final_state.patient_location,
                "parsed_symptoms": final_state.parsed_symptoms,
                "triage_assessment": final_state.triage_result,
                "recommended_doctors": final_state.available_doctors,
                "selected_doctor": final_state.selected_doctor,
                "appointment_booking": final_state.appointment_booking,
                "notifications": final_state.notifications_sent,
                "workflow_metadata": {
                    "duration_seconds": final_state.get_workflow_duration(),
                    "current_step": final_state.current_step,
                    "completed": final_state.workflow_completed,
                    "errors": final_state.errors,
                    "warnings": final_state.warnings
                },
                "summary": final_state.get_summary()
            }
    
    async def process_emergency_case(self, patient_input: str) -> dict:
        """
        Process emergency cases with high priority
        
        Args:
            patient_input: Patient's description of symptoms
            
        Returns:
            Dictionary containing emergency triage results
        """
        
        # For emergency cases, we can skip some steps or modify the workflow
        initial_state = TriageState(
            patient_input=patient_input,
            patient_age=None,
            patient_location=None
        )
        
        # Execute only critical nodes for emergency
        initial_state.update_step("emergency_parse")
        initial_state = await self.nodes.parse_symptoms_node(initial_state)
        
        initial_state.update_step("emergency_triage")
        initial_state = await self.nodes.assess_triage_node(initial_state)
        
        # Force high urgency for emergency cases
        if initial_state.triage_result:
            initial_state.triage_result["urgency_level"] = "high"
            initial_state.triage_result["recommendation"] = "immediate_care"
        
        initial_state.update_step("emergency_doctors")
        initial_state = await self.nodes.find_doctors_node(initial_state)
        
        initial_state.workflow_completed = True
        
        return {
            "patient_input": initial_state.patient_input,
            "triage_assessment": initial_state.triage_result,
            "recommended_doctors": initial_state.available_doctors,
            "selected_doctor": initial_state.selected_doctor,
            "emergency": True,
            "workflow_metadata": {
                "duration_seconds": initial_state.get_workflow_duration(),
                "current_step": initial_state.current_step,
                "completed": initial_state.workflow_completed,
                "errors": initial_state.errors,
                "warnings": initial_state.warnings
            }
        }
    
    def get_workflow_info(self) -> dict:
        """Get information about the workflow structure"""
        return {
            "workflow_name": "Medical Triage Workflow",
            "version": "1.0.0",
            "nodes": [
                "parse_symptoms",
                "assess_triage", 
                "find_doctors",
                "book_appointment",
                "send_notifications"
            ],
            "description": "Complete medical triage workflow from symptom parsing to appointment booking",
            "entry_point": "parse_symptoms",
            "exit_point": "send_notifications"
        }
