"""
MCP Server Resources - Data sources for medical information.
These resources provide access to medical knowledge, doctor databases, 
hospital networks, and appointment systems.
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Any


class MedicalResources:
    """Medical resources provider for MCP server"""
    
    async def medical_knowledge_resource(self) -> Dict:
        """Medical knowledge database with symptoms, conditions, and protocols"""
        return {
            "symptoms_database": {
                "chest_pain": {
                    "red_flags": ["crushing pain", "radiation to arm", "shortness of breath", "sweating"],
                    "differential_diagnosis": ["MI", "angina", "PE", "pneumothorax", "aortic dissection"],
                    "triage_priority": "high"
                },
                "headache": {
                    "red_flags": ["worst headache ever", "neck stiffness", "fever", "altered consciousness"],
                    "differential_diagnosis": ["migraine", "tension", "meningitis", "SAH", "cluster"],
                    "triage_priority": "medium"
                },
                "abdominal_pain": {
                    "red_flags": ["severe pain", "fever", "vomiting", "rigid abdomen"],
                    "differential_diagnosis": ["appendicitis", "cholecystitis", "pancreatitis", "IBS"],
                    "triage_priority": "medium"
                },
                "shortness_of_breath": {
                    "red_flags": ["severe dyspnea", "cyanosis", "chest pain", "fever"],
                    "differential_diagnosis": ["asthma", "COPD", "pneumonia", "PE", "heart failure"],
                    "triage_priority": "high"
                },
                "fever": {
                    "red_flags": ["high fever >39°C", "neck stiffness", "rash", "altered consciousness"],
                    "differential_diagnosis": ["viral infection", "bacterial infection", "meningitis", "sepsis"],
                    "triage_priority": "medium"
                }
            },
            "manchester_triage_protocols": {
                "chest_pain_flowchart": {
                    "immediate": ["cardiac_arrest", "unconscious", "severe_chest_pain_with_sweating"],
                    "very_urgent": ["moderate_chest_pain", "associated_sob", "radiation_to_arm"],
                    "urgent": ["mild_chest_pain", "stable_vitals"],
                    "standard": ["chronic_stable_pain", "no_red_flags"],
                    "non_urgent": ["musculoskeletal_pain", "well_appearing"]
                },
                "headache_flowchart": {
                    "immediate": ["worst_headache_ever", "altered_consciousness"],
                    "very_urgent": ["neck_stiffness", "fever", "focal_neurological_signs"],
                    "urgent": ["severe_headache", "nausea_vomiting"],
                    "standard": ["moderate_headache", "no_red_flags"],
                    "non_urgent": ["mild_headache", "chronic_pattern"]
                }
            },
            "specialty_mapping": {
                "chest_pain": "Cardiology",
                "headache": "Neurology", 
                "abdominal_pain": "Gastroenterology",
                "shortness_of_breath": "Pulmonology",
                "fever": "General Medicine",
                "general_symptoms": "General Medicine"
            }
        }
    
    async def doctor_database_resource(self) -> Dict:
        """Database of available doctors and specialists"""
        return {
            "doctors": [
                {
                    "id": "doc_001",
                    "name": "Dr. Raj Sharma",
                    "specialty": "Cardiology", 
                    "hospital": "Apollo Hospital Delhi",
                    "location": {"lat": 28.5355, "lng": 77.3910},
                    "availability": ["09:00-17:00"],
                    "consultation_fee": 1200,
                    "rating": 4.8,
                    "languages": ["English", "Hindi"],
                    "experience_years": 15
                },
                {
                    "id": "doc_002", 
                    "name": "Dr. Priya Patel",
                    "specialty": "General Medicine",
                    "hospital": "Max Hospital Gurgaon",
                    "location": {"lat": 28.4595, "lng": 77.0266},
                    "availability": ["10:00-18:00"],
                    "consultation_fee": 800,
                    "rating": 4.6,
                    "languages": ["English", "Hindi", "Gujarati"],
                    "experience_years": 12
                },
                {
                    "id": "doc_003",
                    "name": "Dr. Amit Kumar",
                    "specialty": "Neurology",
                    "hospital": "Fortis Hospital Delhi",
                    "location": {"lat": 28.6139, "lng": 77.2090},
                    "availability": ["08:00-16:00"],
                    "consultation_fee": 1500,
                    "rating": 4.9,
                    "languages": ["English", "Hindi"],
                    "experience_years": 18
                },
                {
                    "id": "doc_004",
                    "name": "Dr. Sunita Reddy",
                    "specialty": "Gastroenterology",
                    "hospital": "AIIMS Delhi",
                    "location": {"lat": 28.5665, "lng": 77.2090},
                    "availability": ["09:00-17:00"],
                    "consultation_fee": 500,
                    "rating": 4.7,
                    "languages": ["English", "Hindi", "Telugu"],
                    "experience_years": 20
                },
                {
                    "id": "doc_005",
                    "name": "Dr. Vikram Singh",
                    "specialty": "Pulmonology",
                    "hospital": "Medanta Hospital",
                    "location": {"lat": 28.4595, "lng": 77.0266},
                    "availability": ["10:00-18:00"],
                    "consultation_fee": 1000,
                    "rating": 4.5,
                    "languages": ["English", "Hindi", "Punjabi"],
                    "experience_years": 14
                }
            ]
        }
    
    async def hospital_network_resource(self) -> Dict:
        """Hospital network information"""
        return {
            "hospitals": {
                "government": [
                    {
                        "name": "AIIMS Delhi", 
                        "emergency": True, 
                        "cost": "free",
                        "location": {"lat": 28.5665, "lng": 77.2090},
                        "specialties": ["all"]
                    },
                    {
                        "name": "Safdarjung Hospital", 
                        "emergency": True, 
                        "cost": "free",
                        "location": {"lat": 28.5665, "lng": 77.2090},
                        "specialties": ["all"]
                    }
                ],
                "private": [
                    {
                        "name": "Apollo Hospital", 
                        "emergency": True, 
                        "cost": "paid",
                        "location": {"lat": 28.5355, "lng": 77.3910},
                        "specialties": ["all"]
                    },
                    {
                        "name": "Max Healthcare", 
                        "emergency": True, 
                        "cost": "paid",
                        "location": {"lat": 28.4595, "lng": 77.0266},
                        "specialties": ["all"]
                    },
                    {
                        "name": "Fortis Hospital", 
                        "emergency": True, 
                        "cost": "paid",
                        "location": {"lat": 28.6139, "lng": 77.2090},
                        "specialties": ["all"]
                    }
                ],
                "teleconsult": [
                    {
                        "name": "Practo", 
                        "emergency": False, 
                        "cost": "low",
                        "specialties": ["general", "specialist"]
                    },
                    {
                        "name": "DocsApp", 
                        "emergency": False, 
                        "cost": "low",
                        "specialties": ["general", "specialist"]
                    },
                    {
                        "name": "1mg", 
                        "emergency": False, 
                        "cost": "low",
                        "specialties": ["general"]
                    }
                ]
            }
        }
    
    async def appointment_system_resource(self) -> Dict:
        """Current appointment bookings and availability"""
        from datetime import datetime, timedelta
        
        # Generate current dates for the next 7 days
        today = datetime.now()
        current_dates = {}
        for i in range(7):
            date_str = (today + timedelta(days=i)).strftime("%Y-%m-%d")
            current_dates[date_str] = []
        
        return {
            "current_bookings": [
                {
                    "booking_id": "BOOK_20240908001",
                    "doctor_id": "doc_001",
                    "date": today.strftime("%Y-%m-%d"),
                    "time": "10:00",
                    "patient_name": "John Doe",
                    "status": "confirmed"
                }
            ],
            "availability_matrix": {
                "doc_001": {
                    # Today
                    today.strftime("%Y-%m-%d"): ["14:00", "16:00", "18:00"],
                    # Tomorrow
                    (today + timedelta(days=1)).strftime("%Y-%m-%d"): ["09:00", "11:00", "15:00", "17:00"],
                    # Day after tomorrow
                    (today + timedelta(days=2)).strftime("%Y-%m-%d"): ["10:00", "14:00", "16:00"],
                    # Next 4 days
                    (today + timedelta(days=3)).strftime("%Y-%m-%d"): ["09:00", "11:00", "15:00"],
                    (today + timedelta(days=4)).strftime("%Y-%m-%d"): ["10:00", "14:00", "16:00"],
                    (today + timedelta(days=5)).strftime("%Y-%m-%d"): ["09:00", "11:00", "15:00"],
                    (today + timedelta(days=6)).strftime("%Y-%m-%d"): ["10:00", "14:00", "16:00"]
                },
                "doc_002": {
                    today.strftime("%Y-%m-%d"): ["11:00", "15:00", "17:00"],
                    (today + timedelta(days=1)).strftime("%Y-%m-%d"): ["10:00", "12:00", "16:00"],
                    (today + timedelta(days=2)).strftime("%Y-%m-%d"): ["09:00", "13:00", "15:00"],
                    (today + timedelta(days=3)).strftime("%Y-%m-%d"): ["10:00", "12:00", "16:00"],
                    (today + timedelta(days=4)).strftime("%Y-%m-%d"): ["09:00", "13:00", "15:00"],
                    (today + timedelta(days=5)).strftime("%Y-%m-%d"): ["10:00", "12:00", "16:00"],
                    (today + timedelta(days=6)).strftime("%Y-%m-%d"): ["09:00", "13:00", "15:00"]
                },
                "doc_003": {
                    today.strftime("%Y-%m-%d"): ["09:00", "11:00", "14:00"],
                    (today + timedelta(days=1)).strftime("%Y-%m-%d"): ["08:00", "10:00", "15:00"],
                    (today + timedelta(days=2)).strftime("%Y-%m-%d"): ["09:00", "12:00", "14:00"],
                    (today + timedelta(days=3)).strftime("%Y-%m-%d"): ["08:00", "10:00", "15:00"],
                    (today + timedelta(days=4)).strftime("%Y-%m-%d"): ["09:00", "12:00", "14:00"],
                    (today + timedelta(days=5)).strftime("%Y-%m-%d"): ["08:00", "10:00", "15:00"],
                    (today + timedelta(days=6)).strftime("%Y-%m-%d"): ["09:00", "12:00", "14:00"]
                },
                "doc_004": {
                    today.strftime("%Y-%m-%d"): ["10:00", "14:00", "16:00"],
                    (today + timedelta(days=1)).strftime("%Y-%m-%d"): ["09:00", "11:00", "15:00"],
                    (today + timedelta(days=2)).strftime("%Y-%m-%d"): ["10:00", "13:00", "16:00"],
                    (today + timedelta(days=3)).strftime("%Y-%m-%d"): ["09:00", "11:00", "15:00"],
                    (today + timedelta(days=4)).strftime("%Y-%m-%d"): ["10:00", "13:00", "16:00"],
                    (today + timedelta(days=5)).strftime("%Y-%m-%d"): ["09:00", "11:00", "15:00"],
                    (today + timedelta(days=6)).strftime("%Y-%m-%d"): ["10:00", "13:00", "16:00"]
                },
                "doc_005": {
                    today.strftime("%Y-%m-%d"): ["11:00", "15:00", "17:00"],
                    (today + timedelta(days=1)).strftime("%Y-%m-%d"): ["10:00", "12:00", "16:00"],
                    (today + timedelta(days=2)).strftime("%Y-%m-%d"): ["11:00", "14:00", "17:00"],
                    (today + timedelta(days=3)).strftime("%Y-%m-%d"): ["10:00", "12:00", "16:00"],
                    (today + timedelta(days=4)).strftime("%Y-%m-%d"): ["11:00", "14:00", "17:00"],
                    (today + timedelta(days=5)).strftime("%Y-%m-%d"): ["10:00", "12:00", "16:00"],
                    (today + timedelta(days=6)).strftime("%Y-%m-%d"): ["11:00", "14:00", "17:00"]
                }
            }
        }
