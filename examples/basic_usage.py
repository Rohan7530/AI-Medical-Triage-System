"""
Basic usage examples for the Medical Triage MCP Server + LangGraph Integration.
This file demonstrates how to use the system programmatically.
"""

import asyncio
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.langgraph_workflow.workflow import MedicalTriageLangGraph
from src.mcp_server.server import MedicalMCPServer


async def basic_triage_example():
    """Basic example of using the triage system"""
    
    print("=== BASIC TRIAGE EXAMPLE ===")
    
    # Initialize the system
    triage_system = MedicalTriageLangGraph()
    
    # Process a patient request
    patient_input = "I have chest pain and shortness of breath"
    
    result = await triage_system.process_patient_request(
        patient_input=patient_input,
        patient_age=45,
        patient_location="Delhi"
    )
    
    print(f"Patient Input: {result['patient_input']}")
    print(f"Triage Result: {result['triage_assessment']}")
    print(f"Selected Doctor: {result['selected_doctor']['name'] if result['selected_doctor'] else 'None'}")
    print(f"Appointment Booked: {result['appointment_booking']['success'] if result['appointment_booking'] else False}")


async def mcp_server_example():
    """Example of using the MCP server directly"""
    
    print("\n=== MCP SERVER EXAMPLE ===")
    
    # Initialize MCP server
    mcp_server = MedicalMCPServer()
    
    # List available resources
    resources = await mcp_server.list_resources()
    print("Available Resources:")
    for resource in resources:
        print(f"  - {resource['name']}: {resource['description']}")
    
    # List available tools
    tools = await mcp_server.list_tools()
    print("\nAvailable Tools:")
    for tool in tools:
        print(f"  - {tool['name']}: {tool['description']}")
    
    # Use a tool directly
    print("\nUsing search_symptoms tool:")
    result = await mcp_server.call_tool("search_symptoms", {
        "symptoms": "chest pain with sweating",
        "patient_age": 50
    })
    
    print("Search Result:")
    print(result['content'][0]['text'])


async def emergency_case_example():
    """Example of handling emergency cases"""
    
    print("\n=== EMERGENCY CASE EXAMPLE ===")
    
    triage_system = MedicalTriageLangGraph()
    
    # Emergency case
    emergency_input = "I have the worst headache of my life with neck stiffness"
    
    result = await triage_system.process_emergency_case(emergency_input)
    
    print(f"Emergency Input: {result['patient_input']}")
    print(f"Urgency Level: {result['triage_assessment']['urgency_level']}")
    print(f"Recommendation: {result['triage_assessment']['recommendation']}")
    print(f"Emergency Processing: {result['emergency']}")


async def workflow_info_example():
    """Example of getting workflow information"""
    
    print("\n=== WORKFLOW INFO EXAMPLE ===")
    
    triage_system = MedicalTriageLangGraph()
    workflow_info = triage_system.get_workflow_info()
    
    print("Workflow Information:")
    for key, value in workflow_info.items():
        print(f"  {key}: {value}")


async def main():
    """Run all examples"""
    
    try:
        await basic_triage_example()
        await mcp_server_example()
        await emergency_case_example()
        await workflow_info_example()
        
        print("\n=== ALL EXAMPLES COMPLETED ===")
        
    except Exception as e:
        print(f"Error running examples: {str(e)}")


if __name__ == "__main__":
    asyncio.run(main())
