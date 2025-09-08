"""
Main application entry point for Medical Triage MCP Server + LangGraph Integration.
This script demonstrates the complete medical triage workflow.
"""

import asyncio
import json
import sys
from typing import Dict, Any

# Add src to path for imports
sys.path.append('src')

from src.langgraph_workflow.workflow import MedicalTriageLangGraph
from src.utils.helpers import setup_logging, save_workflow_result, format_triage_result, format_doctor_info


async def main():
    """Main application function"""
    
    # Setup logging
    logger = setup_logging("INFO")
    logger.info("Starting Medical Triage System")
    
    try:
        # Initialize the medical triage system
        logger.info("Initializing Medical Triage LangGraph workflow...")
        triage_system = MedicalTriageLangGraph()
        
        # Example patient requests
        test_cases = [
            {
                "input": "I have severe chest pain with sweating and shortness of breath",
                "age": 45,
                "location": "Delhi"
            },
            {
                "input": "I have a mild headache that started this morning",
                "age": 30,
                "location": "Gurgaon"
            },
            {
                "input": "I have been having abdominal pain for the last 2 days with some nausea",
                "age": 35,
                "location": "Noida"
            }
        ]
        
        print("=" * 80)
        print("MEDICAL TRIAGE SYSTEM - MCP SERVER + LANGGRAPH INTEGRATION")
        print("=" * 80)
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n{'='*20} TEST CASE {i} {'='*20}")
            print(f"Patient Input: {test_case['input']}")
            print(f"Age: {test_case['age']}, Location: {test_case['location']}")
            print("-" * 60)
            
            # Process patient request
            logger.info(f"Processing test case {i}: {test_case['input'][:50]}...")
            result = await triage_system.process_patient_request(
                patient_input=test_case['input'],
                patient_age=test_case['age'],
                patient_location=test_case['location']
            )
            
            # Display results
            print_triage_results(result)
            
            # Save result to file
            filename = save_workflow_result(result, f"test_case_{i}_result.json")
            logger.info(f"Saved result to {filename}")
            
            print("-" * 60)
        
        # Test emergency case
        print(f"\n{'='*20} EMERGENCY TEST CASE {'='*20}")
        emergency_input = "I have the worst headache of my life with neck stiffness and fever"
        print(f"Emergency Input: {emergency_input}")
        print("-" * 60)
        
        emergency_result = await triage_system.process_emergency_case(emergency_input)
        print_triage_results(emergency_result)
        
        # Save emergency result
        emergency_filename = save_workflow_result(emergency_result, "emergency_case_result.json")
        logger.info(f"Saved emergency result to {emergency_filename}")
        
        print("\n" + "=" * 80)
        print("ALL TEST CASES COMPLETED SUCCESSFULLY")
        print("=" * 80)
        
        # Display workflow info
        workflow_info = triage_system.get_workflow_info()
        print(f"\nWorkflow Information:")
        print(json.dumps(workflow_info, indent=2))
        
    except Exception as e:
        logger.error(f"Error in main application: {str(e)}")
        print(f"ERROR: {str(e)}")
        return 1
    
    return 0


def print_triage_results(result: Dict[str, Any]):
    """Print formatted triage results"""
    
    # Patient Input
    print(f"Patient Input: {result.get('patient_input', 'N/A')}")
    
    # Parsed Symptoms
    if result.get('parsed_symptoms'):
        symptoms = result['parsed_symptoms']
        print(f"Chief Complaint: {symptoms.get('chief_complaint', 'N/A')}")
        print(f"Symptoms: {', '.join(symptoms.get('symptoms', []))}")
        print(f"Severity: {symptoms.get('severity', 'N/A')}")
        print(f"Duration: {symptoms.get('duration', 'N/A')}")
    
    # Triage Assessment
    if result.get('triage_assessment'):
        print(f"\nTriage Assessment:")
        print(format_triage_result(result['triage_assessment']))
    
    # Selected Doctor
    if result.get('selected_doctor'):
        print(f"\nSelected Doctor:")
        print(format_doctor_info(result['selected_doctor']))
    
    # Appointment Booking
    if result.get('appointment_booking'):
        booking = result['appointment_booking']
        if booking.get('success'):
            print(f"\nAppointment Booking: ✅ SUCCESS")
            print(f"Booking ID: {booking.get('booking_id', 'N/A')}")
            print(f"Confirmation: {booking.get('confirmation_message', 'N/A')}")
        else:
            print(f"\nAppointment Booking: ❌ FAILED")
            print(f"Error: {booking.get('error', 'Unknown error')}")
    
    # Notifications
    if result.get('notifications'):
        print(f"\nNotifications Sent: {len(result['notifications'])}")
        for notif in result['notifications']:
            print(f"  - {notif.get('channel', 'unknown')}: {notif.get('delivery_status', 'unknown')}")
    
    # Workflow Metadata
    if result.get('workflow_metadata'):
        metadata = result['workflow_metadata']
        print(f"\nWorkflow Duration: {metadata.get('duration_seconds', 0):.2f} seconds")
        print(f"Status: {'✅ COMPLETED' if metadata.get('completed') else '❌ INCOMPLETE'}")
        
        if metadata.get('errors'):
            print(f"Errors: {len(metadata['errors'])}")
            for error in metadata['errors']:
                print(f"  - {error}")
        
        if metadata.get('warnings'):
            print(f"Warnings: {len(metadata['warnings'])}")
            for warning in metadata['warnings']:
                print(f"  - {warning}")


async def interactive_mode():
    """Interactive mode for testing the system"""
    
    print("=" * 80)
    print("MEDICAL TRIAGE SYSTEM - INTERACTIVE MODE")
    print("=" * 80)
    print("Enter patient symptoms (or 'quit' to exit):")
    
    triage_system = MedicalTriageLangGraph()
    
    while True:
        try:
            patient_input = input("\nPatient Input: ").strip()
            
            if patient_input.lower() in ['quit', 'exit', 'q']:
                print("Goodbye!")
                break
            
            if not patient_input:
                print("Please enter patient symptoms.")
                continue
            
            # Get optional patient details
            age_input = input("Patient Age (optional, press Enter to skip): ").strip()
            age = int(age_input) if age_input.isdigit() else None
            
            location_input = input("Patient Location (optional, press Enter to skip): ").strip()
            location = location_input if location_input else None
            
            print("\nProcessing...")
            
            # Process the request
            result = await triage_system.process_patient_request(
                patient_input=patient_input,
                patient_age=age,
                patient_location=location
            )
            
            # Display results
            print_triage_results(result)
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {str(e)}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Medical Triage MCP Server + LangGraph Integration")
    parser.add_argument("--interactive", "-i", action="store_true", 
                       help="Run in interactive mode")
    parser.add_argument("--log-level", default="INFO", 
                       choices=["DEBUG", "INFO", "WARNING", "ERROR"],
                       help="Set logging level")
    
    args = parser.parse_args()
    
    if args.interactive:
        asyncio.run(interactive_mode())
    else:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
