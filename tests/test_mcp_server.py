"""
Test suite for MCP Server functionality.
"""

import pytest
import asyncio
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.mcp_server.server import MedicalMCPServer
from src.mcp_server.resources import MedicalResources
from src.mcp_server.tools import MedicalTools


class TestMedicalMCPServer:
    """Test cases for MedicalMCPServer"""
    
    @pytest.fixture
    def mcp_server(self):
        """Create MCP server instance for testing"""
        return MedicalMCPServer()
    
    @pytest.mark.asyncio
    async def test_list_resources(self, mcp_server):
        """Test listing available resources"""
        resources = await mcp_server.list_resources()
        
        assert len(resources) > 0
        assert all('uri' in resource for resource in resources)
        assert all('name' in resource for resource in resources)
        assert all('description' in resource for resource in resources)
    
    @pytest.mark.asyncio
    async def test_read_resource(self, mcp_server):
        """Test reading resource data"""
        # Test medical knowledge resource
        knowledge = await mcp_server.read_resource("medical://medical_knowledge")
        
        assert 'symptoms_database' in knowledge
        assert 'manchester_triage_protocols' in knowledge
        assert len(knowledge['symptoms_database']) > 0
    
    @pytest.mark.asyncio
    async def test_list_tools(self, mcp_server):
        """Test listing available tools"""
        tools = await mcp_server.list_tools()
        
        assert len(tools) > 0
        assert all('name' in tool for tool in tools)
        assert all('description' in tool for tool in tools)
        assert all('inputSchema' in tool for tool in tools)
    
    @pytest.mark.asyncio
    async def test_call_tool(self, mcp_server):
        """Test calling a tool"""
        result = await mcp_server.call_tool("search_symptoms", {
            "symptoms": "chest pain",
            "patient_age": 45
        })
        
        assert 'content' in result
        assert len(result['content']) > 0
        assert result['content'][0]['type'] == 'text'


class TestMedicalResources:
    """Test cases for MedicalResources"""
    
    @pytest.fixture
    def resources(self):
        """Create resources instance for testing"""
        return MedicalResources()
    
    @pytest.mark.asyncio
    async def test_medical_knowledge_resource(self, resources):
        """Test medical knowledge resource"""
        knowledge = await resources.medical_knowledge_resource()
        
        assert 'symptoms_database' in knowledge
        assert 'manchester_triage_protocols' in knowledge
        assert 'specialty_mapping' in knowledge
        
        # Check specific symptoms
        assert 'chest_pain' in knowledge['symptoms_database']
        assert 'headache' in knowledge['symptoms_database']
    
    @pytest.mark.asyncio
    async def test_doctor_database_resource(self, resources):
        """Test doctor database resource"""
        doctors = await resources.doctor_database_resource()
        
        assert 'doctors' in doctors
        assert len(doctors['doctors']) > 0
        
        # Check doctor structure
        doctor = doctors['doctors'][0]
        required_fields = ['id', 'name', 'specialty', 'hospital', 'rating']
        assert all(field in doctor for field in required_fields)
    
    @pytest.mark.asyncio
    async def test_hospital_network_resource(self, resources):
        """Test hospital network resource"""
        hospitals = await resources.hospital_network_resource()
        
        assert 'hospitals' in hospitals
        assert 'government' in hospitals['hospitals']
        assert 'private' in hospitals['hospitals']
        assert 'teleconsult' in hospitals['hospitals']


class TestMedicalTools:
    """Test cases for MedicalTools"""
    
    @pytest.fixture
    def tools(self):
        """Create tools instance for testing"""
        return MedicalTools()
    
    @pytest.mark.asyncio
    async def test_search_symptoms_tool(self, tools):
        """Test symptom search tool"""
        result = await tools.search_symptoms_tool("chest pain with sweating", 45)
        
        assert 'matched_conditions' in result
        assert 'search_query' in result
        assert 'timestamp' in result
        assert 'urgency_assessment' in result
    
    @pytest.mark.asyncio
    async def test_find_doctors_tool(self, tools):
        """Test doctor finding tool"""
        result = await tools.find_doctors_tool(
            specialty="Cardiology",
            location="Delhi",
            budget_range="medium"
        )
        
        assert 'doctors' in result
        assert 'search_criteria' in result
        assert 'total_found' in result
    
    @pytest.mark.asyncio
    async def test_check_availability_tool(self, tools):
        """Test availability checking tool"""
        result = await tools.check_availability_tool("doc_001")
        
        assert 'doctor_id' in result
        assert 'availability' in result
        assert 'checked_at' in result
    
    @pytest.mark.asyncio
    async def test_book_appointment_tool(self, tools):
        """Test appointment booking tool"""
        result = await tools.book_appointment_tool(
            doctor_id="doc_001",
            date="2024-01-15",
            time="10:00",
            patient_details={"name": "Test Patient", "phone": "1234567890"}
        )
        
        assert 'success' in result
        assert 'booking_id' in result
        assert 'appointment_details' in result
    
    @pytest.mark.asyncio
    async def test_send_notification_tool(self, tools):
        """Test notification sending tool"""
        result = await tools.send_notification_tool(
            recipient="1234567890",
            message="Test notification",
            channel="sms"
        )
        
        assert 'success' in result
        assert 'notification_id' in result
        assert 'channel' in result
        assert 'recipient' in result
    
    def test_get_tool_schema(self, tools):
        """Test tool schema generation"""
        schema = tools.get_tool_schema("search_symptoms")
        
        assert 'type' in schema
        assert 'properties' in schema
        assert 'required' in schema


if __name__ == "__main__":
    pytest.main([__file__])
