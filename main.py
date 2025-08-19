import streamlit as st
import time
import json
import os

# Page configuration - HARUS di paling atas
st.set_page_config(
    page_title="AI Email Generator", 
    layout="centered",
    page_icon="📧",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {font-size: 2.5rem; color: #1f4e79; margin-bottom: 1rem;}
    .sub-header {font-size: 1.5rem; color: #2e75b6; margin-top: 1.5rem;}
    .success-box {background-color: #e2f0d9; padding: 15px; border-radius: 5px; border-left: 5px solid #70ad47;}
    .info-box {background-color: #deeaf6; padding: 15px; border-radius: 5px; border-left: 5px solid #5b9bd5;}
    .stButton button {background-color: #4472c4; color: white; font-weight: bold;}
    .stButton button:hover {background-color: #2e75b6;}
    </style>
""", unsafe_allow_html=True)

# Initialize session state variables
if "jobs" not in st.session_state:
    st.session_state.jobs = []
if "generated_emails" not in st.session_state:
    st.session_state.generated_emails = {}
if "chain" not in st.session_state:
    st.session_state.chain = None
if "portfolio" not in st.session_state:
    st.session_state.portfolio = None
if "initialized" not in st.session_state:
    st.session_state.initialized = False

# Sidebar for configuration
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    
    # API key input
    api_key = st.text_input(
        "GROQ API Key", 
        type="password",
        help="Get your API key from https://console.groq.com",
        value=st.secrets.get("GROQ_API_KEY", "") if st.secrets.get("GROQ_API_KEY") else ""
    )
    
    model_name = st.selectbox(
        "Model", 
        options=["llama3-8b-8192", "llama3-70b-8192", "mixtral-8x7b-32768"],
        help="Select the Groq model to use"
    )
    
    top_k = st.slider("Number of portfolio links", min_value=1, max_value=5, value=2)
    
    # Initialize components
    if st.button("Initialize Components"):
        if not api_key:
            st.error("Please enter a valid GROQ API key")
        else:
            try:
                with st.spinner("Initializing AI components..."):
                    # Import inside function to avoid circular issues
                    from chains import Chain
                    from portfolio import Portfolio
                    
                    st.session_state.chain = Chain(api_key, model_name)
                    st.session_state.portfolio = Portfolio()
                    st.session_state.initialized = True
                st.success("Components initialized successfully!")
            except Exception as e:
                st.error(f"Initialization failed: {str(e)}")

# Main content
st.markdown('<h1 class="main-header">📧 AI Cold Email Generator</h1>', unsafe_allow_html=True)

# Check if components are initialized
if not st.session_state.initialized:
    st.info("💡 Please initialize the components from the sidebar first.")
    st.stop()

# Input section
st.markdown("### 📋 Paste Job Description")
page_data = st.text_area(
    "Paste scraped job text here:", 
    height=200,
    placeholder="Paste the job description or career page content here...",
    help="You can copy-paste text from any job posting or career page"
)

# Options
col1, col2 = st.columns(2)
with col1:
    tone = st.selectbox("Email Tone:", ["formal", "concise", "friendly", "enthusiastic", "professional"])
with col2:
    email_length = st.select_slider("Email Length:", options=["Short", "Medium", "Long"], value="Medium")

# Action buttons
col1, col2, col3 = st.columns(3)
with col1:
    extract_btn = st.button("🔍 Extract Jobs", use_container_width=True)
with col2:
    clear_btn = st.button("🗑️ Clear All", use_container_width=True)
with col3:
    sample_btn = st.button("📋 Load Sample", use_container_width=True)

if sample_btn:
    sample_text = """Software Engineer Job Opening
    
    We are looking for a skilled Software Engineer with 3+ years of experience in Python, JavaScript, and cloud technologies. 
    The ideal candidate will have experience with React, Node.js, and AWS. 
    Responsibilities include developing new features, maintaining existing codebase, and collaborating with cross-functional teams.
    
    Senior Data Scientist Position
    
    Join our data team as a Senior Data Scientist. Requirements include 5+ years of experience with machine learning, 
    Python, SQL, and big data technologies like Spark and Hadoop. You will build predictive models and analyze large datasets."""
    
    page_data = sample_text
    st.rerun()

if clear_btn:
    st.session_state.jobs = []
    st.session_state.generated_emails = {}
    st.rerun()

if extract_btn:
    if not page_data.strip():
        st.warning("⚠️ Please paste job text first.")
    else:
        with st.spinner("Extracting job information..."):
            try:
                jobs = st.session_state.chain.extract_jobs(page_data)
                st.session_state.jobs = jobs
                st.session_state.generated_emails = {}  # Clear previous emails
                st.markdown(f'<div class="success-box">✅ Found {len(jobs)} job(s).</div>', unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Error extracting jobs: {str(e)}")

# Display extracted jobs
if st.session_state.jobs:
    st.markdown("### 📋 Extracted Jobs")
    
    for i, job in enumerate(st.session_state.jobs):
        with st.expander(f"Job {i+1}: {job.get('role', 'Unknown Role')}", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Role:** " + job.get('role', 'N/A'))
                st.markdown("**Experience:** " + job.get('experience', 'N/A'))
                st.markdown("**Skills:** " + ", ".join(job.get('skills', [])) if isinstance(job.get('skills'), list) else job.get('skills', 'N/A'))
            
            with col2:
                st.markdown("**Description:**")
                st.write(job.get('description', 'No description available'))
            
            # Generate email button for this job
            if st.button(f"✉️ Generate Email", key=f"generate_{i}"):
                with st.spinner("Generating email..."):
                    try:
                        links = st.session_state.portfolio.query_links(job.get("skills", []), top_k)
                        email = st.session_state.chain.write_mail(job, links, tone, email_length)
                        st.session_state.generated_emails[i] = email
                    except Exception as e:
                        st.error(f"Error generating email: {str(e)}")
            
            # Show generated email if available
            if i in st.session_state.generated_emails:
                st.markdown("---")
                st.markdown("#### 📧 Generated Email")
                st.text_area("Email Content:", st.session_state.generated_emails[i], height=250, key=f"email_{i}")
                
                # Email actions
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("📋 Copy to Clipboard", key=f"copy_{i}"):
                        st.code(st.session_state.generated_emails[i])
                        st.success("Email copied to clipboard!")
                with col2:
                    if st.button("🔄 Regenerate", key=f"regenerate_{i}"):
                        del st.session_state.generated_emails[i]
                        st.rerun()

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>Built with ❤️ using Streamlit and Groq AI</div>", 
    unsafe_allow_html=True
)