"""
Medical Triage System - Streamlit Frontend
Fast and useful interface for the MCP + LangGraph medical triage system
"""

import streamlit as st
import asyncio
import json
import sys
import os
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Add src to path
sys.path.append('src')

from src.langgraph_workflow.workflow import MedicalTriageLangGraph
from src.mcp_server.server import MedicalMCPServer

# Page config
st.set_page_config(
    page_title="🏥 Medical Triage System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .urgency-high {
        background-color: #ffebee;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #f44336;
    }
    .urgency-medium {
        background-color: #fff3e0;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #ff9800;
    }
    .urgency-low {
        background-color: #e8f5e8;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #4caf50;
    }
    .success-box {
        background-color: #e8f5e8;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 2px solid #4caf50;
    }
    .error-box {
        background-color: #ffebee;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 2px solid #f44336;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'triage_results' not in st.session_state:
    st.session_state.triage_results = []
if 'workflow_system' not in st.session_state:
    st.session_state.workflow_system = None

@st.cache_resource
def get_triage_system():
    """Get cached triage system"""
    return MedicalTriageLangGraph()

async def process_triage(patient_input, age, location):
    """Process triage asynchronously"""
    system = get_triage_system()
    return await system.process_patient_request(
        patient_input=patient_input,
        patient_age=age,
        patient_location=location
    )

def main():
    # Header
    st.markdown('<h1 class="main-header">🏥 Medical Triage System</h1>', unsafe_allow_html=True)
    st.markdown("**AI-Powered Medical Triage with MCP Server + LangGraph Integration**")
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 System Status")
        
        # Check system status
        try:
            system = get_triage_system()
            st.success("✅ System Online")
            st.info(f"🤖 Model: qwen2.5:7b")
            st.info(f"🌐 Server: 192.168.7.56:11434")
        except Exception as e:
            st.error(f"❌ System Error: {str(e)}")
        
        st.header("📊 Quick Stats")
        if st.session_state.triage_results:
            total_cases = len(st.session_state.triage_results)
            high_urgency = len([r for r in st.session_state.triage_results if r.get('triage_assessment', {}).get('urgency_level') == 'high'])
            st.metric("Total Cases", total_cases)
            st.metric("High Urgency", high_urgency)
            st.metric("Success Rate", f"{len([r for r in st.session_state.triage_results if r.get('appointment_booking', {}).get('success')])/total_cases*100:.1f}%")
    
    # Main content
    tab1, tab2, tab3, tab4 = st.tabs(["🏥 Triage", "📊 Analytics", "👨‍⚕️ Doctors", "⚙️ System"])
    
    with tab1:
        st.header("Patient Triage")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Patient input form
            with st.form("triage_form"):
                st.subheader("Patient Information")
                
                patient_input = st.text_area(
                    "Describe your symptoms:",
                    placeholder="e.g., I have severe chest pain with sweating and shortness of breath",
                    height=100
                )
                
                col_age, col_location = st.columns(2)
                with col_age:
                    age = st.number_input("Age", min_value=0, max_value=120, value=30)
                with col_location:
                    location = st.selectbox("Location", ["Delhi", "Gurgaon", "Noida", "Mumbai", "Bangalore"])
                
                submitted = st.form_submit_button("🚀 Start Triage", use_container_width=True)
                
                if submitted and patient_input:
                    with st.spinner("🔄 Processing triage..."):
                        try:
                            # Process triage
                            result = asyncio.run(process_triage(patient_input, age, location))
                            
                            # Store result
                            result['timestamp'] = datetime.now().isoformat()
                            st.session_state.triage_results.append(result)
                            
                            # Display results
                            display_triage_result(result)
                            
                        except Exception as e:
                            st.error(f"Error processing triage: {str(e)}")
        
        with col2:
            st.subheader("💡 Quick Examples")
            examples = [
                "I have severe chest pain with sweating",
                "I have a mild headache that started this morning",
                "I have been having abdominal pain for 2 days",
                "I have the worst headache of my life with neck stiffness"
            ]
            
            for example in examples:
                if st.button(f"📝 {example[:30]}...", key=f"example_{example[:10]}"):
                    st.session_state.example_text = example
                    st.rerun()
            
            if 'example_text' in st.session_state:
                st.text_area("Selected example:", value=st.session_state.example_text, height=60)
    
    with tab2:
        st.header("📊 Analytics Dashboard")
        
        if st.session_state.triage_results:
            # Create analytics
            df = pd.DataFrame(st.session_state.triage_results)
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Urgency distribution
                urgency_counts = df['triage_assessment'].apply(lambda x: x.get('urgency_level', 'unknown') if x else 'unknown').value_counts()
                fig_urgency = px.pie(values=urgency_counts.values, names=urgency_counts.index, title="Urgency Level Distribution")
                st.plotly_chart(fig_urgency, use_container_width=True)
            
            with col2:
                # Success rate
                success_rate = df['appointment_booking'].apply(lambda x: x.get('success', False) if x else False).mean() * 100
                fig_success = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = success_rate,
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': "Booking Success Rate (%)"},
                    gauge = {'axis': {'range': [None, 100]},
                            'bar': {'color': "darkblue"},
                            'steps': [{'range': [0, 50], 'color': "lightgray"},
                                     {'range': [50, 80], 'color': "yellow"},
                                     {'range': [80, 100], 'color': "green"}]}
                ))
                st.plotly_chart(fig_success, use_container_width=True)
            
            # Recent cases table
            st.subheader("Recent Cases")
            recent_data = []
            for result in st.session_state.triage_results[-10:]:
                recent_data.append({
                    'Time': result.get('timestamp', '')[:19],
                    'Symptoms': result.get('patient_input', '')[:50] + '...',
                    'Urgency': result.get('triage_assessment', {}).get('urgency_level', 'unknown'),
                    'Doctor': result.get('selected_doctor', {}).get('name', 'N/A'),
                    'Booked': '✅' if result.get('appointment_booking', {}).get('success') else '❌'
                })
            
            if recent_data:
                st.dataframe(pd.DataFrame(recent_data), use_container_width=True)
        else:
            st.info("No triage results yet. Start with the Triage tab!")
    
    with tab3:
        st.header("👨‍⚕️ Doctor Database")
        
        # Get doctor information
        try:
            system = get_triage_system()
            mcp_server = system.nodes.mcp_server
            
            # Get doctor data
            doctor_data = asyncio.run(mcp_server.read_resource("medical://doctor_database"))
            doctors = doctor_data['doctors']
            
            # Create doctor dataframe
            df_doctors = pd.DataFrame(doctors)
            
            # Filters
            col1, col2, col3 = st.columns(3)
            with col1:
                specialty_filter = st.selectbox("Specialty", ["All"] + list(df_doctors['specialty'].unique()))
            with col2:
                rating_filter = st.slider("Minimum Rating", 0.0, 5.0, 0.0, 0.1)
            with col3:
                fee_filter = st.slider("Max Fee (₹)", 0, 2000, 2000, 100)
            
            # Filter doctors
            filtered_doctors = df_doctors.copy()
            if specialty_filter != "All":
                filtered_doctors = filtered_doctors[filtered_doctors['specialty'] == specialty_filter]
            filtered_doctors = filtered_doctors[filtered_doctors['rating'] >= rating_filter]
            filtered_doctors = filtered_doctors[filtered_doctors['consultation_fee'] <= fee_filter]
            
            # Display doctors
            st.dataframe(
                filtered_doctors[['name', 'specialty', 'hospital', 'rating', 'consultation_fee', 'experience_years']],
                use_container_width=True
            )
            
            # Doctor availability
            st.subheader("📅 Check Availability")
            selected_doctor = st.selectbox("Select Doctor", filtered_doctors['name'].tolist())
            
            if selected_doctor:
                doctor_id = filtered_doctors[filtered_doctors['name'] == selected_doctor]['id'].iloc[0]
                
                if st.button("Check Availability"):
                    with st.spinner("Checking availability..."):
                        try:
                            availability = asyncio.run(mcp_server.call_tool("check_availability", {"doctor_id": doctor_id}))
                            availability_data = json.loads(availability["content"][0]["text"])
                            
                            # Display availability
                            for date, slots in availability_data["availability"].items():
                                if slots:
                                    st.write(f"**{date}**: {', '.join(slots)}")
                        except Exception as e:
                            st.error(f"Error checking availability: {str(e)}")
        
        except Exception as e:
            st.error(f"Error loading doctor data: {str(e)}")
    
    with tab4:
        st.header("⚙️ System Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🔧 System Status")
            try:
                system = get_triage_system()
                workflow_info = system.get_workflow_info()
                
                st.json(workflow_info)
                
                # Test system
                if st.button("🧪 Test System"):
                    with st.spinner("Testing system..."):
                        try:
                            test_result = asyncio.run(process_triage("I have chest pain", 30, "Delhi"))
                            st.success("✅ System test successful!")
                            st.json(test_result)
                        except Exception as e:
                            st.error(f"❌ System test failed: {str(e)}")
            
            except Exception as e:
                st.error(f"System error: {str(e)}")
        
        with col2:
            st.subheader("📋 Recent Results")
            if st.session_state.triage_results:
                # Download results
                results_json = json.dumps(st.session_state.triage_results, indent=2, default=str)
                st.download_button(
                    label="📥 Download Results",
                    data=results_json,
                    file_name=f"triage_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
                
                # Clear results
                if st.button("🗑️ Clear All Results"):
                    st.session_state.triage_results = []
                    st.rerun()
            else:
                st.info("No results to display")

def display_triage_result(result):
    """Display triage result in a nice format"""
    
    # Urgency level styling
    urgency = result.get('triage_assessment', {}).get('urgency_level', 'medium')
    urgency_colors = {
        'high': '🔴 HIGH URGENCY',
        'medium': '🟡 MEDIUM URGENCY',
        'low': '🟢 LOW URGENCY'
    }
    
    st.markdown(f"### {urgency_colors.get(urgency, '🟡 MEDIUM URGENCY')}")
    
    # Triage assessment
    if result.get('triage_assessment'):
        assessment = result['triage_assessment']
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Condition", assessment.get('condition', 'N/A'))
        with col2:
            st.metric("Confidence", f"{assessment.get('confidence_score', 0)*100:.1f}%")
        with col3:
            st.metric("Recommendation", assessment.get('recommendation', 'N/A'))
        
        if assessment.get('reasoning'):
            st.info(f"**Reasoning**: {assessment['reasoning']}")
    
    # Selected doctor
    if result.get('selected_doctor'):
        doctor = result['selected_doctor']
        st.subheader("👨‍⚕️ Selected Doctor")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            st.write(f"**Dr. {doctor.get('name', 'N/A')}**")
            st.write(f"Specialty: {doctor.get('specialty', 'N/A')}")
            st.write(f"Hospital: {doctor.get('hospital', 'N/A')}")
            st.write(f"Rating: {doctor.get('rating', 'N/A')}/5.0")
        with col2:
            st.write(f"Fee: ₹{doctor.get('consultation_fee', 'N/A')}")
            st.write(f"Experience: {doctor.get('experience_years', 'N/A')} years")
    
    # Appointment booking
    if result.get('appointment_booking'):
        booking = result['appointment_booking']
        
        if booking.get('success'):
            st.markdown('<div class="success-box">', unsafe_allow_html=True)
            st.success("✅ Appointment Booked Successfully!")
            st.write(f"**Booking ID**: {booking.get('booking_id', 'N/A')}")
            st.write(f"**Confirmation**: {booking.get('confirmation_message', 'N/A')}")
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="error-box">', unsafe_allow_html=True)
            st.error("❌ Appointment Booking Failed")
            st.write(f"**Error**: {booking.get('error', 'Unknown error')}")
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Notifications
    if result.get('notifications'):
        st.subheader("📱 Notifications Sent")
        for notif in result['notifications']:
            st.write(f"✅ {notif.get('channel', 'unknown').upper()}: {notif.get('delivery_status', 'unknown')}")
    
    # Workflow metadata
    if result.get('workflow_metadata'):
        metadata = result['workflow_metadata']
        st.subheader("📊 Workflow Info")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Duration", f"{metadata.get('duration_seconds', 0):.2f}s")
        with col2:
            st.metric("Status", "✅ Completed" if metadata.get('completed') else "❌ Failed")
        with col3:
            errors = len(metadata.get('errors', []))
            warnings = len(metadata.get('warnings', []))
            st.metric("Issues", f"{errors} errors, {warnings} warnings")

if __name__ == "__main__":
    main()
