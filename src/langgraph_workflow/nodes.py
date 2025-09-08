
"""
LangGraph workflow nodes implementation.
Each node represents a step in the medical triage process.
"""

import json
import os
from typing import Dict, List, Any
from langchain_ollama import OllamaLLM, ChatOllama
from ..mcp_server.server import MedicalMCPServer
from .state import TriageState


class WorkflowNodes:
	"""Implementation of LangGraph workflow nodes"""
	
	def __init__(self):
		# Read LLM config from environment (for HF Spaces / Streamlit Cloud)
		use_llm = os.getenv("USE_LLM", "true").lower() == "true"
		model = os.getenv("LLM_MODEL", "qwen2.5:7b")
		base_url = os.getenv("LLM_BASE_URL")  # No default; must be provided via env if USE_LLM=true
		
		self.llm = None
		if use_llm and base_url:
			self.llm = ChatOllama(
				model=model,
				base_url=base_url,
				temperature=0.1
			)
		self.mcp_server = MedicalMCPServer()
	
	async def parse_symptoms_node(self, state: TriageState) -> TriageState:
		"""
		Node 1: Parse patient symptoms using LLM + MCP medical knowledge
		"""
		state.update_step("parse_symptoms")
		
		try:
			# Get medical knowledge from MCP server
			medical_knowledge = await self.mcp_server.read_resource("medical://medical_knowledge")
			
			# Build prompt
			prompt = f"""
			Patient says: "{state.patient_input}"
			
			Available medical conditions in database: {list(medical_knowledge['symptoms_database'].keys())}
			
			Parse this into structured format:
			{{
				"chief_complaint": "main condition category",
				"symptoms": ["list", "of", "symptoms"],
				"severity": "mild/moderate/severe",
				"duration": "time period",
				"additional_notes": "any additional relevant information"
			}}
			
			Return only JSON.
			"""
			
			if self.llm is None:
				# LLM not configured → fallback
				raise RuntimeError("LLM not configured via LLM_BASE_URL / USE_LLM=false")
			
			response = self.llm.invoke(prompt)
			try:
				# Extract content from ChatOllama response
				response_text = response.content if hasattr(response, 'content') else str(response)
				state.parsed_symptoms = json.loads(response_text)
			except json.JSONDecodeError:
				# Fallback parsing
				state.parsed_symptoms = {
					"chief_complaint": "general_symptoms",
					"symptoms": [state.patient_input],
					"severity": "moderate",
					"duration": "recent",
					"additional_notes": "LLM parsing failed, using fallback"
				}
				state.add_warning("LLM parsing failed, using fallback parsing")
			
		except Exception as e:
			# Fallback parsing (no LLM or failure)
			if "LLM not configured" not in str(e):
				state.add_error(f"Failed to parse symptoms: {str(e)}")
			state.parsed_symptoms = {
				"chief_complaint": "general_symptoms",
				"symptoms": [state.patient_input],
				"severity": "moderate",
				"duration": "recent",
				"additional_notes": "Fallback parsing used"
			}
		
		return state
	
	async def assess_triage_node(self, state: TriageState) -> TriageState:
		"""
		Node 2: Perform Manchester Triage using MCP medical tools
		"""
		state.update_step("assess_triage")
		
		try:
			if not state.parsed_symptoms:
				state.add_error("No parsed symptoms available for triage")
				return state
			
			# Use MCP server to search for symptom information
			search_result = await self.mcp_server.call_tool(
				"search_symptoms",
				{
					"symptoms": " ".join(state.parsed_symptoms["symptoms"]),
					"patient_age": state.patient_age or 30
				}
			)
			
			# Extract triage information
			search_data = json.loads(search_result["content"][0]["text"])
			
			# Rule-based triage decision
			if search_data["matched_conditions"]:
				# Find highest urgency condition
				highest_urgency = max(
					search_data["matched_conditions"], 
					key=lambda x: {"high": 3, "medium": 2, "low": 1}.get(x["urgency"], 1)
				)
				
				state.triage_result = {
					"urgency_level": highest_urgency["urgency"],
					"condition": highest_urgency["condition"],
					"red_flags": highest_urgency["red_flags"],
					"differential_diagnosis": highest_urgency["differential_diagnosis"],
					"recommendation": "immediate_care" if highest_urgency["urgency"] == "high" else "scheduled_care",
					"confidence_score": 0.8,
					"reasoning": f"Matched condition: {highest_urgency['condition']} with {highest_urgency['urgency']} urgency"
				}
			else:
				# Default triage for unmatched symptoms
				state.triage_result = {
					"urgency_level": "medium",
					"condition": "general_symptoms", 
					"red_flags": [],
					"differential_diagnosis": ["general_medical_condition"],
					"recommendation": "scheduled_care",
					"confidence_score": 0.5,
					"reasoning": "No specific condition matched, defaulting to medium urgency"
				}
				state.add_warning("No specific medical condition matched")
			
			# Check for red flags
			if search_data.get("red_flags_found"):
				state.triage_result["red_flags_found"] = search_data["red_flags_found"]
				state.triage_result["urgency_level"] = "high"
				state.triage_result["recommendation"] = "immediate_care"
				state.triage_result["reasoning"] += f" Red flags detected: {search_data['red_flags_found']}"
			
		except Exception as e:
			state.add_error(f"Failed to assess triage: {str(e)}")
			# Fallback triage
			state.triage_result = {
				"urgency_level": "medium",
				"condition": "general_symptoms",
				"red_flags": [],
				"differential_diagnosis": ["general_medical_condition"],
				"recommendation": "scheduled_care",
				"confidence_score": 0.3,
				"reasoning": "Triage assessment failed, using fallback"
			}
		
		return state
	
	async def find_doctors_node(self, state: TriageState) -> TriageState:
		"""
		Node 3: Find appropriate doctors using MCP server
		"""
		state.update_step("find_doctors")
		
		try:
			if not state.triage_result:
				state.add_error("No triage result available for doctor search")
				return state
			
			# Determine required specialty based on triage result
			specialty_mapping = {
				"chest_pain": "Cardiology",
				"headache": "Neurology",
				"abdominal_pain": "Gastroenterology",
				"shortness_of_breath": "Pulmonology",
				"fever": "General Medicine",
				"general_symptoms": "General Medicine"
			}
			
			required_specialty = specialty_mapping.get(
				state.triage_result["condition"], 
				"General Medicine"
			)
			
			# Determine budget range based on urgency
			budget_range = "high" if state.is_high_urgency() else "medium"
			
			# Use MCP server to find doctors
			doctor_search_result = await self.mcp_server.call_tool(
				"find_doctors",
				{
					"specialty": required_specialty,
					"location": state.patient_location or "Delhi",
					"budget_range": budget_range
				}
			)
			
			search_data = json.loads(doctor_search_result["content"][0]["text"])
			state.available_doctors = search_data["doctors"]
			
			# Auto-select best doctor (highest rated, closest)
			if state.available_doctors:
				state.selected_doctor = state.available_doctors[0]
			else:
				# Fallback to General Medicine if no specialists found
				state.add_warning(f"No {required_specialty} doctors found, trying General Medicine")
				
				fallback_result = await self.mcp_server.call_tool(
					"find_doctors",
					{
						"specialty": "General Medicine",
						"location": state.patient_location or "Delhi",
						"budget_range": budget_range
					}
				)
				
				fallback_data = json.loads(fallback_result["content"][0]["text"])
				state.available_doctors = fallback_data["doctors"]
				
				if state.available_doctors:
					state.selected_doctor = state.available_doctors[0]
					state.add_warning("Found General Medicine doctor as fallback")
				else:
					state.add_error("No doctors found even for General Medicine")
			
		except Exception as e:
			state.add_error(f"Failed to find doctors: {str(e)}")
			state.available_doctors = []
		
		return state
	
	async def book_appointment_node(self, state: TriageState) -> TriageState:
		"""
		Node 4: Book appointment using MCP server
		"""
		state.update_step("book_appointment")
		
		try:
			if not state.selected_doctor:
				state.appointment_booking = {
					"success": False, 
					"error": "No doctor selected",
					"reason": "No suitable doctors were found in the previous step"
				}
				return state
			
			# Check availability first
			availability_result = await self.mcp_server.call_tool(
				"check_availability",
				{"doctor_id": state.selected_doctor["id"]}
			)
			
			availability_data = json.loads(availability_result["content"][0]["text"])
			
			# Book first available slot
			available_slots = availability_data["availability"]
			if available_slots:
				# Find the earliest available slot
				earliest_date = None
				earliest_time = None
				
				for date, times in available_slots.items():
					if times:
						earliest_date = date
						earliest_time = times[0]
						break
				
				if earliest_date and earliest_time:
					booking_result = await self.mcp_server.call_tool(
						"book_appointment",
						{
							"doctor_id": state.selected_doctor["id"],
							"date": earliest_date,
							"time": earliest_time,
							"patient_details": {
								"name": "Patient", 
								"phone": "1234567890",
								"age": state.patient_age
							}
						}
					)
					
					booking_data = json.loads(booking_result["content"][0]["text"])
					state.appointment_booking = booking_data
				else:
					state.appointment_booking = {
						"success": False,
						"error": "No available slots found",
						"reason": "Doctor has no available appointment slots"
					}
			else:
				state.appointment_booking = {
					"success": False,
					"error": "No availability data",
					"reason": "Could not retrieve doctor availability"
				}
		
		except Exception as e:
			state.add_error(f"Failed to book appointment: {str(e)}")
			state.appointment_booking = {
				"success": False,
				"error": f"Booking failed: {str(e)}"
			}
		
		return state
	
	async def send_notifications_node(self, state: TriageState) -> TriageState:
		"""
		Node 5: Send confirmation notifications using MCP server
		"""
		state.update_step("send_notifications")
		
		try:
			notifications = []
			
			if state.appointment_booking and state.appointment_booking.get("success"):
				# Send SMS notification
				notification_result = await self.mcp_server.call_tool(
					"send_notification",
					{
						"recipient": "1234567890",
						"message": f"Appointment confirmed: {state.appointment_booking['confirmation_message']}",
						"channel": "sms"
					}
				)
				
				notification_data = json.loads(notification_result["content"][0]["text"])
				notifications.append(notification_data)
				
				# Send email notification if high urgency
				if state.is_high_urgency():
					email_result = await self.mcp_server.call_tool(
						"send_notification",
						{
							"recipient": "patient@example.com",
							"message": f"URGENT: {state.appointment_booking['confirmation_message']} - Please arrive 15 minutes early",
							"channel": "email"
						}
					)
					
					email_data = json.loads(email_result["content"][0]["text"])
					notifications.append(email_data)
			
			state.notifications_sent = notifications
			
			# Mark workflow as completed
			state.workflow_completed = True
			state.update_step("completed")
			
		except Exception as e:
			state.add_error(f"Failed to send notifications: {str(e)}")
			state.notifications_sent = []
		
		return state
