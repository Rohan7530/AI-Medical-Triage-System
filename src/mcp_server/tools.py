"""
MCP Server Tools - Functions that AI agents can call.
These tools provide medical functionality like symptom search, 
doctor finding, appointment booking, and notifications.
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from .resources import MedicalResources


class MedicalTools:
    """Medical tools provider for MCP server"""
    
    def __init__(self):
        self.resources = MedicalResources()
    
    async def search_symptoms_tool(self, symptoms: str, patient_age: int = None) -> Dict:
        """Search medical knowledge for symptom information"""
        knowledge = await self.resources.medical_knowledge_resource()
        
        # Improved keyword matching (in real app, use vector search)
        matched_conditions = []
        symptoms_lower = symptoms.lower()
        
        # Create a mapping of common symptom keywords to database conditions
        symptom_keywords = {
            "chest pain": "chest_pain",
            "chest discomfort": "chest_pain", 
            "heart pain": "chest_pain",
            "headache": "headache",
            "head pain": "headache",
            "migraine": "headache",
            "abdominal pain": "abdominal_pain",
            "stomach pain": "abdominal_pain",
            "belly pain": "abdominal_pain",
            "shortness of breath": "shortness_of_breath",
            "breathing difficulty": "shortness_of_breath",
            "dyspnea": "shortness_of_breath",
            "fever": "fever",
            "high temperature": "fever",
            "temperature": "fever"
        }
        
        # Check for keyword matches first
        for keyword, condition in symptom_keywords.items():
            if keyword in symptoms_lower and condition in knowledge["symptoms_database"]:
                data = knowledge["symptoms_database"][condition]
                matched_conditions.append({
                    "condition": condition,
                    "urgency": data["triage_priority"],
                    "red_flags": data["red_flags"],
                    "differential_diagnosis": data["differential_diagnosis"]
                })
        
        # Also check direct database condition matches
        for symptom, data in knowledge["symptoms_database"].items():
            if symptom.lower() in symptoms_lower or any(
                keyword in symptoms_lower for keyword in symptom.split("_")
            ):
                # Avoid duplicates
                if not any(mc["condition"] == symptom for mc in matched_conditions):
                    matched_conditions.append({
                        "condition": symptom,
                        "urgency": data["triage_priority"],
                        "red_flags": data["red_flags"],
                        "differential_diagnosis": data["differential_diagnosis"]
                    })
        
        # Check for red flags in the symptoms
        red_flags_found = []
        for condition_data in matched_conditions:
            for red_flag in condition_data["red_flags"]:
                if red_flag.lower() in symptoms_lower:
                    red_flags_found.append(red_flag)
        
        return {
            "matched_conditions": matched_conditions,
            "red_flags_found": red_flags_found,
            "search_query": symptoms,
            "patient_age": patient_age,
            "timestamp": datetime.now().isoformat(),
            "urgency_assessment": self._assess_urgency(matched_conditions, red_flags_found)
        }
    
    async def find_doctors_tool(self, 
                              specialty: str = None, 
                              location: str = None,
                              max_distance: float = 25.0,
                              budget_range: str = "medium") -> Dict:
        """Find suitable doctors based on criteria"""
        
        doctor_db = await self.resources.doctor_database_resource()
        suitable_doctors = []
        
        for doctor in doctor_db["doctors"]:
            # Filter by specialty
            if specialty and specialty.lower() not in doctor["specialty"].lower():
                continue
                
            # Filter by budget
            if budget_range == "low" and doctor["consultation_fee"] > 500:
                continue
            elif budget_range == "medium" and doctor["consultation_fee"] > 1000:
                continue
            elif budget_range == "high" and doctor["consultation_fee"] < 1000:
                continue
            
            # Add distance calculation here (simplified)
            doctor["distance_km"] = self._calculate_distance(location, doctor["location"])
            suitable_doctors.append(doctor)
        
        # Sort by rating and distance
        suitable_doctors.sort(key=lambda x: (-x["rating"], x["distance_km"]))
        
        return {
            "doctors": suitable_doctors[:5],  # Top 5
            "search_criteria": {
                "specialty": specialty,
                "location": location,
                "budget_range": budget_range,
                "max_distance": max_distance
            },
            "total_found": len(suitable_doctors)
        }
    
    async def check_availability_tool(self, doctor_id: str, date: str = None) -> Dict:
        """Check doctor's appointment availability"""
        
        appointment_data = await self.resources.appointment_system_resource()
        availability = appointment_data["availability_matrix"].get(doctor_id, {})
        
        if date:
            slots = availability.get(date, [])
            result = {date: slots}
        else:
            # Return next 3 days availability
            result = {}
            for i in range(3):
                check_date = (datetime.now() + timedelta(days=i)).strftime("%Y-%m-%d")
                result[check_date] = availability.get(check_date, [])
        
        return {
            "doctor_id": doctor_id,
            "availability": result,
            "checked_at": datetime.now().isoformat(),
            "next_available": self._find_next_available_slot(result)
        }
    
    async def book_appointment_tool(self,
                                  doctor_id: str,
                                  date: str,
                                  time: str,
                                  patient_details: Dict) -> Dict:
        """Book appointment with specified doctor"""
        
        # Check if slot is still available
        availability_result = await self.check_availability_tool(doctor_id, date)
        available_slots = availability_result["availability"].get(date, [])
        
        if time not in available_slots:
            return {
                "success": False,
                "error": f"Time slot {time} is no longer available",
                "available_slots": available_slots
            }
        
        # In real implementation, integrate with hospital booking systems
        booking_id = f"BOOK_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        return {
            "success": True,
            "booking_id": booking_id,
            "appointment_details": {
                "doctor_id": doctor_id,
                "date": date,
                "time": time,
                "patient": patient_details.get("name", "Unknown"),
                "phone": patient_details.get("phone", ""),
                "status": "confirmed",
                "created_at": datetime.now().isoformat()
            },
            "confirmation_message": f"Appointment booked successfully. Booking ID: {booking_id}",
            "reminder": "You will receive a reminder 24 hours before your appointment."
        }
    
    async def send_notification_tool(self, 
                                   recipient: str,
                                   message: str,
                                   channel: str = "sms") -> Dict:
        """Send notification to patient"""
        
        # Mock notification sending
        notification_id = f"NOTIF_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        return {
            "success": True,
            "notification_id": notification_id,
            "channel": channel,
            "recipient": recipient,
            "message": message,
            "sent_at": datetime.now().isoformat(),
            "delivery_status": "delivered"
        }
    
    async def get_medical_guidelines_tool(self, condition: str) -> Dict:
        """Get medical guidelines for specific condition"""
        
        # Mock medical guidelines
        guidelines = {
            "chest_pain": {
                "immediate_actions": ["Check vitals", "ECG", "Oxygen if needed", "IV access"],
                "red_flags": ["ST elevation", "Hypotension", "Altered consciousness", "Severe pain"],
                "treatment_protocol": "ACS protocol",
                "follow_up": "Cardiology referral within 24 hours",
                "medications": ["Aspirin", "Nitroglycerin", "Morphine if needed"]
            },
            "headache": {
                "immediate_actions": ["Neurological exam", "Check BP", "Assess consciousness"],
                "red_flags": ["Worst headache ever", "Neck stiffness", "Focal neurological signs"],
                "treatment_protocol": "Headache protocol",
                "follow_up": "Neurology referral if red flags",
                "medications": ["Paracetamol", "NSAIDs", "Triptans if migraine"]
            },
            "abdominal_pain": {
                "immediate_actions": ["Abdominal exam", "Check vitals", "Assess for peritonitis"],
                "red_flags": ["Rigid abdomen", "Rebound tenderness", "Fever", "Vomiting"],
                "treatment_protocol": "Abdominal pain protocol",
                "follow_up": "Surgery referral if acute abdomen",
                "medications": ["Analgesics", "Antiemetics"]
            }
        }
        
        return {
            "condition": condition,
            "guidelines": guidelines.get(condition, {}),
            "source": "Medical Guidelines Database v2.1",
            "last_updated": "2024-01-01",
            "protocol_version": "2024.1"
        }
    
    def get_tool_schema(self, tool_name: str) -> Dict:
        """Get JSON schema for tool parameters"""
        schemas = {
            "search_symptoms": {
                "type": "object",
                "properties": {
                    "symptoms": {"type": "string", "description": "Patient symptoms description"},
                    "patient_age": {"type": "integer", "description": "Patient age"}
                },
                "required": ["symptoms"]
            },
            "find_doctors": {
                "type": "object", 
                "properties": {
                    "specialty": {"type": "string", "description": "Medical specialty required"},
                    "location": {"type": "string", "description": "Patient location"},
                    "budget_range": {"type": "string", "enum": ["low", "medium", "high"]},
                    "max_distance": {"type": "number", "description": "Maximum distance in km"}
                }
            },
            "check_availability": {
                "type": "object",
                "properties": {
                    "doctor_id": {"type": "string", "description": "Doctor ID to check"},
                    "date": {"type": "string", "description": "Specific date (YYYY-MM-DD)"}
                },
                "required": ["doctor_id"]
            },
            "book_appointment": {
                "type": "object",
                "properties": {
                    "doctor_id": {"type": "string", "description": "Doctor ID"},
                    "date": {"type": "string", "description": "Appointment date"},
                    "time": {"type": "string", "description": "Appointment time"},
                    "patient_details": {"type": "object", "description": "Patient information"}
                },
                "required": ["doctor_id", "date", "time", "patient_details"]
            },
            "send_notification": {
                "type": "object",
                "properties": {
                    "recipient": {"type": "string", "description": "Recipient contact"},
                    "message": {"type": "string", "description": "Message content"},
                    "channel": {"type": "string", "enum": ["sms", "email", "push"]}
                },
                "required": ["recipient", "message"]
            },
            "get_medical_guidelines": {
                "type": "object",
                "properties": {
                    "condition": {"type": "string", "description": "Medical condition"}
                },
                "required": ["condition"]
            }
        }
        return schemas.get(tool_name, {})
    
    def _assess_urgency(self, matched_conditions: List[Dict], red_flags_found: List[str]) -> str:
        """Assess overall urgency based on conditions and red flags"""
        if red_flags_found:
            return "high"
        
        if matched_conditions:
            max_urgency = max(
                matched_conditions, 
                key=lambda x: {"high": 3, "medium": 2, "low": 1}.get(x["urgency"], 1)
            )
            return max_urgency["urgency"]
        
        return "medium"
    
    def _calculate_distance(self, location: str, doctor_location: Dict) -> float:
        """Calculate distance between patient and doctor (simplified)"""
        # Mock distance calculation - in real app, use geocoding and distance calculation
        return 5.0 + (hash(location) % 20)  # Random distance between 5-25 km
    
    def _find_next_available_slot(self, availability: Dict) -> Optional[Dict]:
        """Find the next available appointment slot"""
        for date, slots in availability.items():
            if slots:
                return {"date": date, "time": slots[0]}
        return None
