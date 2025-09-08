"""
MCP Server implementation for medical services.
This is the main MCP server that exposes medical resources and tools
following the Model Context Protocol.
"""

import json
from typing import Dict, List, Any
from .resources import MedicalResources
from .tools import MedicalTools


class MedicalMCPServer:
	"""
	MCP Server that exposes medical resources and tools
	Following the Model Context Protocol pattern
	"""
	
	def __init__(self):
		self.server_name = "medical-triage-server"
		self.version = "1.0.0"
		
		# Initialize resources and tools
		self.resources_provider = MedicalResources()
		self.tools_provider = MedicalTools()
		
		# Initialize resources (data sources)
		self.resources = {
			"medical_knowledge": self.resources_provider.medical_knowledge_resource,
			"doctor_database": self.resources_provider.doctor_database_resource,
			"hospital_network": self.resources_provider.hospital_network_resource,
			"appointment_system": self.resources_provider.appointment_system_resource
		}
		
		# Initialize tools (functions AI can call)
		self.tools = {
			"search_symptoms": self.tools_provider.search_symptoms_tool,
			"find_doctors": self.tools_provider.find_doctors_tool,
			"check_availability": self.tools_provider.check_availability_tool,
			"book_appointment": self.tools_provider.book_appointment_tool,
			"send_notification": self.tools_provider.send_notification_tool,
			"get_medical_guidelines": self.tools_provider.get_medical_guidelines_tool
		}
		
		# Initialize prompts (reusable templates)
		self.prompts = {
			"triage_assessment": self.triage_prompt_template,
			"doctor_recommendation": self.doctor_recommendation_template,
			"appointment_confirmation": self.appointment_confirmation_template
		}
	
	async def list_resources(self) -> List[Dict]:
		"""MCP Protocol: List available resources"""
		return [
			{
				"uri": f"medical://{name}",
				"name": name,
				"description": self._get_resource_description(name),
				"mimeType": "application/json"
			}
			for name in self.resources.keys()
		]
	
	async def read_resource(self, uri: str) -> Dict:
		"""MCP Protocol: Read resource data"""
		resource_name = uri.replace("medical://", "")
		if resource_name in self.resources:
			resource_func = self.resources[resource_name]
			return await resource_func()
		else:
			raise ValueError(f"Resource not found: {uri}")
	
	async def list_tools(self) -> List[Dict]:
		"""MCP Protocol: List available tools"""
		return [
			{
				"name": name,
				"description": self._get_tool_description(name),
				"inputSchema": self.tools_provider.get_tool_schema(name)
			}
			for name in self.tools.keys()
		]
	
	async def call_tool(self, name: str, arguments: Dict) -> Dict:
		"""MCP Protocol: Execute tool"""
		if name in self.tools:
			tool_func = self.tools[name]
			result = await tool_func(**arguments)
			return {
				"content": [
					{
						"type": "text",
						"text": json.dumps(result, indent=2)
					}
				]
			}
		else:
			raise ValueError(f"Tool not found: {name}")
	
	def _get_resource_description(self, resource_name: str) -> str:
		"""Get description for a resource"""
		descriptions = {
			"medical_knowledge": "Medical knowledge database with symptoms, conditions, and triage protocols",
			"doctor_database": "Database of available doctors and specialists with their information",
			"hospital_network": "Network of hospitals including government, private, and teleconsult options",
			"appointment_system": "Current appointment bookings and availability matrix"
		}
		return descriptions.get(resource_name, f"Medical resource: {resource_name}")
	
	def _get_tool_description(self, tool_name: str) -> str:
		"""Get description for a tool"""
		descriptions = {
			"search_symptoms": "Search medical knowledge for symptom information and triage assessment",
			"find_doctors": "Find suitable doctors based on specialty, location, and budget criteria",
			"check_availability": "Check doctor's appointment availability for specific dates",
			"book_appointment": "Book appointment with specified doctor and time slot",
			"send_notification": "Send notification to patient via SMS, email, or push notification",
			"get_medical_guidelines": "Get medical guidelines and protocols for specific conditions"
		}
		return descriptions.get(tool_name, f"Medical tool: {tool_name}")
	
	# ==========================================================================
	# PROMPT TEMPLATES
	# ==========================================================================
	
	def triage_prompt_template(self, symptoms: str, medical_data: Dict) -> str:
		"""Template for triage assessment prompts"""
		return f"""
		Based on the patient symptoms: {symptoms}
		And medical knowledge: {json.dumps(medical_data, indent=2)}
		
		Perform Manchester Triage assessment and return:
		1. Urgency level (RED/ORANGE/YELLOW/GREEN/BLUE)
		2. Recommended care setting
		3. Reasoning for triage decision
		4. Red flags identified
		5. Next steps for patient care
		"""
	
	def doctor_recommendation_template(self, triage_result: Dict, available_doctors: List[Dict]) -> str:
		"""Template for doctor recommendation prompts"""
		return f"""
		Based on triage assessment: {json.dumps(triage_result, indent=2)}
		And available doctors: {json.dumps(available_doctors, indent=2)}
		
		Recommend the most appropriate doctor considering:
		1. Medical specialty match
		2. Urgency level
		3. Doctor availability
		4. Patient preferences (location, cost)
		
		Provide reasoning for the recommendation.
		"""
	
	def appointment_confirmation_template(self, booking_details: Dict) -> str:
		"""Template for appointment confirmation prompts"""
		return f"""
		Appointment booking details: {json.dumps(booking_details, indent=2)}
		
		Generate a patient-friendly confirmation message including:
		1. Doctor name and specialty
		2. Date and time
		3. Hospital/clinic location
		4. Preparation instructions
		5. Contact information for changes
		"""
