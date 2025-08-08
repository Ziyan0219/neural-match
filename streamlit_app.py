import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json

# Configure page
st.set_page_config(
    page_title="NeuroConnect Dashboard",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API base URL
API_BASE = "http://localhost:8000/api"

def get_dashboard_data():
    """Fetch dashboard data from API"""
    try:
        response = requests.get(f"{API_BASE}/analytics/dashboard")
        return response.json() if response.status_code == 200 else None
    except:
        return None

def get_profiles(limit=100):
    """Fetch profiles from API"""
    try:
        response = requests.get(f"{API_BASE}/profiles", params={"limit": limit})
        return response.json() if response.status_code == 200 else []
    except:
        return []

def get_opportunities():
    """Fetch opportunities from API"""
    try:
        response = requests.get(f"{API_BASE}/opportunities")
        return response.json() if response.status_code == 200 else []
    except:
        return []

def get_network_growth():
    """Fetch network growth data"""
    try:
        response = requests.get(f"{API_BASE}/analytics/network-growth")
        return response.json() if response.status_code == 200 else None
    except:
        return None

def get_message_effectiveness():
    """Fetch message effectiveness data"""
    try:
        response = requests.get(f"{API_BASE}/analytics/message-effectiveness")
        return response.json() if response.status_code == 200 else None
    except:
        return None

# Main app
def main():
    st.title("🧠 NeuroConnect Dashboard")
    st.markdown("### Neural AI人脉自动化系统")
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a page",
        ["Overview", "Profile Discovery", "Message Generator", "Network Analysis", "Opportunities", "Settings"]
    )
    
    if page == "Overview":
        show_overview()
    elif page == "Profile Discovery":
        show_profile_discovery()
    elif page == "Message Generator":
        show_message_generator()
    elif page == "Network Analysis":
        show_network_analysis()
    elif page == "Opportunities":
        show_opportunities()
    elif page == "Settings":
        show_settings()

def show_overview():
    """Show overview dashboard"""
    st.header("📊 System Overview")
    
    # Get dashboard data
    dashboard_data = get_dashboard_data()
    
    if dashboard_data:
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Profiles", 
                dashboard_data['profiles']['total'],
                delta=f"+{dashboard_data['profiles']['high_priority']} high priority"
            )
        
        with col2:
            st.metric(
                "Connected", 
                dashboard_data['profiles']['connected'],
                delta=f"{dashboard_data['profiles']['connection_rate']:.1f}% rate"
            )
        
        with col3:
            st.metric(
                "Active Conversations", 
                dashboard_data['conversations']['active'],
                delta=f"{dashboard_data['conversations']['response_rate']:.1f}% response rate"
            )
        
        with col4:
            st.metric(
                "Opportunities", 
                dashboard_data['opportunities']['active'],
                delta=f"+{dashboard_data['opportunities']['applied']} applied"
            )
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Connection Status")
            connection_data = {
                'Status': ['Connected', 'Pending', 'Not Connected'],
                'Count': [
                    dashboard_data['profiles']['connected'],
                    dashboard_data['profiles']['pending_connections'],
                    dashboard_data['profiles']['total'] - 
                    dashboard_data['profiles']['connected'] - 
                    dashboard_data['profiles']['pending_connections']
                ]
            }
            fig = px.pie(
                values=connection_data['Count'],
                names=connection_data['Status'],
                title="Profile Connection Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Network Growth")
            network_data = get_network_growth()
            if network_data and network_data.get('connections_over_time'):
                df = pd.DataFrame(network_data['connections_over_time'])
                df['date'] = pd.to_datetime(df['date'])
                fig = px.line(
                    df, 
                    x='date', 
                    y='count',
                    title="Daily New Connections"
                )
                st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("Unable to load dashboard data. Make sure the API is running.")

def show_profile_discovery():
    """Show profile discovery interface"""
    st.header("🔍 Profile Discovery")
    
    # Discovery controls
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Search Criteria")
        company = st.text_input("Target Company", placeholder="e.g., Neuralink, Meta, Google")
        position = st.text_input("Position Keywords", placeholder="e.g., Neural Engineer, AI Researcher")
        school = st.selectbox("University", ["", "Carnegie Mellon University", "Stanford", "MIT", "Berkeley"])
        keywords = st.text_input("Research Keywords", placeholder="e.g., BCI, Neural AI, Machine Learning")
        limit = st.slider("Max Profiles to Discover", 10, 100, 50)
    
    with col2:
        st.subheader("Discovery Actions")
        if st.button("🚀 Start Discovery"):
            with st.spinner("Discovering profiles..."):
                search_criteria = {
                    "company": company,
                    "position": position,
                    "school": school,
                    "keywords": keywords
                }
                
                try:
                    response = requests.post(
                        f"{API_BASE}/profiles/discover",
                        json=search_criteria,
                        params={"limit": limit}
                    )
                    
                    if response.status_code == 200:
                        discovered = response.json()
                        st.success(f"✅ Discovered {len(discovered)} profiles!")
                        
                        # Show discovered profiles
                        if discovered:
                            df = pd.DataFrame(discovered)
                            st.dataframe(df[['name', 'current_company', 'position', 'relevance_score']])
                    else:
                        st.error("Discovery failed. Check API connection.")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    # Show existing profiles
    st.subheader("Existing Profiles")
    profiles = get_profiles()
    
    if profiles:
        # Filter controls
        col1, col2, col3 = st.columns(3)
        with col1:
            min_score = st.slider("Min Relevance Score", 0, 100, 50)
        with col2:
            company_filter = st.selectbox("Filter by Company", ["All"] + list(set([p.get('current_company', '') for p in profiles if p.get('current_company')])))
        with col3:
            status_filter = st.selectbox("Connection Status", ["All", "not_connected", "pending", "connected"])
        
        # Filter profiles
        filtered_profiles = profiles
        if min_score > 0:
            filtered_profiles = [p for p in filtered_profiles if p.get('relevance_score', 0) >= min_score]
        if company_filter != "All":
            filtered_profiles = [p for p in filtered_profiles if p.get('current_company') == company_filter]
        if status_filter != "All":
            filtered_profiles = [p for p in filtered_profiles if p.get('connection_status') == status_filter]
        
        # Display profiles
        if filtered_profiles:
            df = pd.DataFrame(filtered_profiles)
            
            # Score distribution
            fig = px.histogram(df, x='relevance_score', bins=20, title="Relevance Score Distribution")
            st.plotly_chart(fig, use_container_width=True)
            
            # Top profiles table
            st.subheader(f"Top Profiles ({len(filtered_profiles)} total)")
            display_cols = ['name', 'current_company', 'position', 'relevance_score', 'connection_status']
            st.dataframe(
                df[display_cols].head(20),
                use_container_width=True
            )
        else:
            st.info("No profiles match the current filters.")

def show_message_generator():
    """Show message generator interface"""
    st.header("💬 Message Generator")
    
    # Get profiles for selection
    profiles = get_profiles()
    
    if profiles:
        # Profile selection
        profile_names = [f"{p.get('name', 'Unknown')} - {p.get('current_company', 'Unknown')}" for p in profiles]
        selected_profile_idx = st.selectbox("Select Target Profile", range(len(profile_names)), format_func=lambda x: profile_names[x])
        selected_profile = profiles[selected_profile_idx]
        
        # Display profile info
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Target Profile")
            st.write(f"**Name:** {selected_profile.get('name', 'N/A')}")
            st.write(f"**Company:** {selected_profile.get('current_company', 'N/A')}")
            st.write(f"**Position:** {selected_profile.get('position', 'N/A')}")
            st.write(f"**Relevance Score:** {selected_profile.get('relevance_score', 0)}")
        
        with col2:
            st.subheader("Message Configuration")
            message_type = st.selectbox(
                "Message Type",
                ["connection_request", "initial_message", "follow_up", "meeting_request"]
            )
            
            use_research = st.checkbox("Include Research Analysis", value=True)
            num_variants = st.slider("Number of Variants", 1, 5, 3)
        
        # Generate message
        if st.button("🎯 Generate Personalized Message"):
            with st.spinner("Generating message..."):
                try:
                    # Create conversation first (simplified)
                    conv_response = requests.post(
                        f"{API_BASE}/conversations/",
                        json={"profile_id": selected_profile['id']}
                    )
                    
                    if conv_response.status_code == 200:
                        conversation = conv_response.json()
                        
                        # Generate message variants
                        gen_response = requests.post(
                            f"{API_BASE}/conversations/{conversation['id']}/generate-variants",
                            json={
                                "message_type": message_type,
                                "context": {
                                    "purpose": "networking",
                                    "use_research_analysis": use_research
                                }
                            },
                            params={"num_variants": num_variants}
                        )
                        
                        if gen_response.status_code == 200:
                            variants = gen_response.json()['variants']
                            
                            st.success("✅ Messages generated successfully!")
                            
                            for i, variant in enumerate(variants, 1):
                                st.subheader(f"Variant {i}")
                                st.text_area(
                                    f"Generated Message {i}",
                                    value=variant['content'],
                                    height=150,
                                    key=f"variant_{i}"
                                )
                                
                                # Show quality score if available
                                if 'quality_score' in variant:
                                    score = variant['quality_score'].get('overall_score', 0)
                                    st.metric(f"Quality Score", f"{score}/10")
                        else:
                            st.error("Failed to generate messages")
                    else:
                        st.error("Failed to create conversation")
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    else:
        st.info("No profiles available. Please discover some profiles first.")

def show_network_analysis():
    """Show network analysis"""
    st.header("📈 Network Analysis")
    
    # Message effectiveness
    msg_data = get_message_effectiveness()
    if msg_data:
        st.subheader("Message Effectiveness")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Response rates by type
            if msg_data.get('response_rates_by_type'):
                df = pd.DataFrame(msg_data['response_rates_by_type'])
                fig = px.bar(
                    df, 
                    x='message_type', 
                    y='response_rate',
                    title="Response Rate by Message Type (%)"
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Confidence vs response
            if msg_data.get('confidence_vs_response'):
                df = pd.DataFrame(msg_data['confidence_vs_response'])
                fig = px.bar(
                    df, 
                    x='confidence_level', 
                    y='response_rate',
                    title="Response Rate by AI Confidence (%)"
                )
                st.plotly_chart(fig, use_container_width=True)
    
    # Network growth over time
    network_data = get_network_growth()
    if network_data:
        st.subheader("Network Growth")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if network_data.get('connections_over_time'):
                df = pd.DataFrame(network_data['connections_over_time'])
                df['date'] = pd.to_datetime(df['date'])
                fig = px.line(
                    df, 
                    x='date', 
                    y='count',
                    title="Daily New Connections"
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if network_data.get('discoveries_over_time'):
                df = pd.DataFrame(network_data['discoveries_over_time'])
                df['date'] = pd.to_datetime(df['date'])
                fig = px.line(
                    df, 
                    x='date', 
                    y='count',
                    title="Daily Profile Discoveries"
                )
                st.plotly_chart(fig, use_container_width=True)

def show_opportunities():
    """Show opportunities management"""
    st.header("💼 Opportunities")
    
    opportunities = get_opportunities()
    
    if opportunities:
        # Opportunity metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            active_count = len([o for o in opportunities if o.get('status') == 'active'])
            st.metric("Active Opportunities", active_count)
        
        with col2:
            applied_count = len([o for o in opportunities if o.get('status') == 'applied'])
            st.metric("Applied", applied_count)
        
        with col3:
            interviewing_count = len([o for o in opportunities if o.get('status') == 'interviewing'])
            st.metric("Interviewing", interviewing_count)
        
        with col4:
            avg_score = sum([o.get('relevance_score', 0) for o in opportunities]) / len(opportunities)
            st.metric("Avg Relevance", f"{avg_score:.1f}")
        
        # Opportunities table
        st.subheader("All Opportunities")
        
        # Filter controls
        col1, col2 = st.columns(2)
        with col1:
            status_filter = st.selectbox("Filter by Status", ["All", "active", "applied", "interviewing", "offer"])
        with col2:
            min_relevance = st.slider("Min Relevance Score", 0, 100, 0)
        
        # Filter opportunities
        filtered_opps = opportunities
        if status_filter != "All":
            filtered_opps = [o for o in filtered_opps if o.get('status') == status_filter]
        if min_relevance > 0:
            filtered_opps = [o for o in filtered_opps if o.get('relevance_score', 0) >= min_relevance]
        
        if filtered_opps:
            df = pd.DataFrame(filtered_opps)
            display_cols = ['title', 'company', 'relevance_score', 'status', 'discovered_at']
            st.dataframe(df[display_cols], use_container_width=True)
            
            # Opportunities by company
            company_counts = df['company'].value_counts()
            fig = px.bar(
                x=company_counts.values,
                y=company_counts.index,
                orientation='h',
                title="Opportunities by Company"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No opportunities match the current filters.")
    else:
        st.info("No opportunities found.")

def show_settings():
    """Show settings and configuration"""
    st.header("⚙️ Settings")
    
    # API Configuration
    st.subheader("API Configuration")
    st.info("API is running at: http://localhost:8000")
    
    # Test API connection
    if st.button("Test API Connection"):
        try:
            response = requests.get(f"{API_BASE}/../health")
            if response.status_code == 200:
                st.success("✅ API connection successful!")
            else:
                st.error("❌ API connection failed!")
        except:
            st.error("❌ Cannot connect to API. Make sure the server is running.")
    
    # System Settings
    st.subheader("System Settings")
    
    # Discovery settings
    with st.expander("Discovery Settings"):
        st.slider("Daily Connection Limit", 1, 50, 20)
        st.slider("Min Delay Between Actions (seconds)", 60, 300, 120)
        st.checkbox("Respect robots.txt", value=True)
    
    # Message settings
    with st.expander("Message Generation Settings"):
        st.selectbox("Default Message Tone", ["professional", "casual", "academic", "enthusiastic"])
        st.checkbox("Include Research Analysis by Default", value=True)
        st.slider("AI Confidence Threshold", 0.0, 1.0, 0.7)
    
    # Database info
    st.subheader("Database Status")
    dashboard_data = get_dashboard_data()
    if dashboard_data:
        st.json({
            "Total Profiles": dashboard_data['profiles']['total'],
            "Total Conversations": dashboard_data['conversations']['active'],
            "API Status": "Connected"
        })

if __name__ == "__main__":
    main()