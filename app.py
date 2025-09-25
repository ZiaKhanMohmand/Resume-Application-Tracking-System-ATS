from dotenv import load_dotenv

load_dotenv()
import base64
import streamlit as st
import os
import io
from PIL import Image 
import pdf2image
import google.generativeai as genai

# Set page config must be the first Streamlit command
st.set_page_config(
    page_title="ATS Resume Expert", 
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Advanced Custom CSS with beautiful color combinations and animations
st.markdown("""
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Root color variables */
    :root {
        --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        --secondary-gradient: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        --success-gradient: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        --warning-gradient: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
        --dark-gradient: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        --light-bg: #f8fafc;
        --card-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
        --hover-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
    }
    
    /* Main app background with animated gradient */
    .stApp {
        background: linear-gradient(-45deg, #ee7752, #e73c7e, #23a6d5, #23d5ab);
        background-size: 400% 400%;
        animation: gradientShift 15s ease infinite;
        font-family: 'Inter', sans-serif;
    }
    
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Header styling with glassmorphism */
    .main-header {
        background: rgba(255, 255, 255, 0.25);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 2rem;
        margin: 2rem 0;
        border: 1px solid rgba(255, 255, 255, 0.18);
        text-align: center;
        box-shadow: var(--card-shadow);
    }
    
    .main-header h1 {
        background: var(--primary-gradient);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 3.5rem;
        font-weight: 700;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    .main-header p {
        color: rgba(255, 255, 255, 0.9);
        font-size: 1.2rem;
        margin-top: 0.5rem;
        font-weight: 400;
    }
    
    /* Enhanced button styling with hover effects */
    .stButton > button {
        width: 100%;
        background: var(--primary-gradient);
        color: white;
        padding: 1rem 2rem;
        border: none;
        border-radius: 15px;
        cursor: pointer;
        font-size: 1rem;
        font-weight: 500;
        margin: 0.5rem 0;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 8px 16px rgba(102, 126, 234, 0.3);
        position: relative;
        overflow: hidden;
        font-family: 'Inter', sans-serif;
    }
    
    .stButton > button:before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
        transition: left 0.5s;
    }
    
    .stButton > button:hover:before {
        left: 100%;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: var(--hover-shadow);
        color: white !important;
    }
    
    /* Specific button color variations */
    .stButton > button:nth-child(1) { background: var(--success-gradient); }
    .stButton > button:nth-child(2) { background: var(--secondary-gradient); }
    .stButton > button:nth-child(3) { background: var(--warning-gradient); }
    .stButton > button:nth-child(4) { background: var(--dark-gradient); }
    
    /* Input field styling */
    .stTextArea > div > div > textarea {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 15px;
        border: 2px solid transparent;
        padding: 1rem;
        font-family: 'Inter', sans-serif;
        transition: all 0.3s ease;
        backdrop-filter: blur(10px);
    }
    
    .stTextArea > div > div > textarea:focus {
        border: 2px solid #667eea;
        box-shadow: 0 0 20px rgba(102, 126, 234, 0.3);
        outline: none;
    }
    
    /* File uploader styling */
    .stFileUploader > div {
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        border: 2px dashed rgba(255, 255, 255, 0.3);
        padding: 2rem;
        text-align: center;
        transition: all 0.3s ease;
        margin: 1rem 0;
    }
    
    .stFileUploader > div:hover {
        border-color: rgba(255, 255, 255, 0.6);
        background: rgba(255, 255, 255, 0.25);
        transform: translateY(-2px);
    }
    
    .stFileUploader label {
        color: white !important;
        font-weight: 500;
        font-size: 1.1rem;
    }
    
    /* Enhanced expander styling */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.2) !important;
        backdrop-filter: blur(10px) !important;
        color: white !important;
        font-size: 1.2rem !important;
        font-weight: 600 !important;
        border-radius: 15px !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        padding: 1rem !important;
        transition: all 0.3s ease !important;
    }
    
    .streamlit-expanderHeader:hover {
        background: rgba(255, 255, 255, 0.3) !important;
        transform: translateY(-2px) !important;
        box-shadow: var(--card-shadow) !important;
    }
    
    .streamlit-expanderContent {
        background: rgba(255, 255, 255, 0.95) !important;
        backdrop-filter: blur(10px) !important;
        padding: 2rem !important;
        border-radius: 0 0 15px 15px !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-top: none !important;
        margin-top: -1px !important;
        box-shadow: var(--card-shadow) !important;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
    }
    
    /* Warning message styling */
    .stAlert > div {
        background: rgba(255, 193, 7, 0.9);
        backdrop-filter: blur(10px);
        border-radius: 10px;
        border: none;
        color: white;
        font-weight: 500;
    }
    
    /* Success message styling */
    .stSuccess > div {
        background: rgba(40, 167, 69, 0.9);
        backdrop-filter: blur(10px);
        border-radius: 10px;
        border: none;
        color: white;
        font-weight: 500;
    }
    
    /* Column styling */
    .element-container {
        margin: 0.5rem 0;
    }
    
    /* Custom info cards */
    .info-card {
        background: rgba(255, 255, 255, 0.2);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(255, 255, 255, 0.2);
        transition: all 0.3s ease;
    }
    
    .info-card:hover {
        transform: translateY(-5px);
        box-shadow: var(--hover-shadow);
    }
    
    .info-card h3 {
        color: white;
        margin-bottom: 1rem;
        font-weight: 600;
    }
    
    .info-card p {
        color: rgba(255, 255, 255, 0.8);
        line-height: 1.6;
    }
    
    /* Floating elements animation */
    @keyframes float {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-20px); }
        100% { transform: translateY(0px); }
    }
    
    .floating {
        animation: float 6s ease-in-out infinite;
    }
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.3);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(255, 255, 255, 0.5);
    }
    
    /* Loading animation */
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
    
    .loading {
        animation: pulse 2s infinite;
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .main-header h1 {
            font-size: 2.5rem;
        }
        
        .main-header {
            padding: 1.5rem;
            margin: 1rem 0;
        }
        
        .stButton > button {
            padding: 0.8rem 1.5rem;
            font-size: 0.9rem;
        }
    }
    </style>
""", unsafe_allow_html=True)

# Custom header with glassmorphism effect
st.markdown("""
    <div class="main-header floating">
        <h1>🎯 ATS Resume Expert</h1>
        <p>Advanced AI-Powered Resume Analysis & Career Guidance Platform</p>
    </div>
""", unsafe_allow_html=True)

# Configure Google AI
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

def get_gemini_response(input_prompt, pdf_content, prompt):
    model = genai.GenerativeModel('gemini-1.5-flash')
    response = model.generate_content([input_prompt, pdf_content[0], prompt])
    return response.text

def input_pdf_setup(uploaded_file):
    if uploaded_file is not None:
        # Convert the PDF to image
        images = pdf2image.convert_from_bytes(uploaded_file.read())
        first_page = images[0]
        
        # Convert to bytes
        img_byte_arr = io.BytesIO()
        first_page.save(img_byte_arr, format='JPEG')
        img_byte_arr = img_byte_arr.getvalue()
        
        pdf_parts = [
            {
                "mime_type": "image/jpeg",
                "data": base64.b64encode(img_byte_arr).decode()
            }
        ]
        return pdf_parts
    else: 
        raise FileNotFoundError("No file uploaded")

# Create a beautiful info section
col_info1, col_info2, col_info3 = st.columns(3)

with col_info1:
    st.markdown("""
        <div class="info-card">
            <h3>📊 Smart Analysis</h3>
            <p>Advanced AI algorithms analyze your resume against job descriptions with precision and provide detailed insights.</p>
        </div>
    """, unsafe_allow_html=True)

with col_info2:
    st.markdown("""
        <div class="info-card">
            <h3>🚀 Career Growth</h3>
            <p>Get personalized recommendations for skills, certifications, and improvements to accelerate your career.</p>
        </div>
    """, unsafe_allow_html=True)

with col_info3:
    st.markdown("""
        <div class="info-card">
            <h3>✨ Professional Edge</h3>
            <p>Generate optimized resumes and compelling cover letters that stand out to hiring managers.</p>
        </div>
    """, unsafe_allow_html=True)

# Main input section
st.markdown("### 📝 Job Description")
input_text = st.text_area(
    "",
    placeholder="Paste the job description here to get tailored analysis...",
    height=150,
    key="input"
)

st.markdown("### 📄 Upload Resume")
uploaded_file = st.file_uploader(
    "",
    type=["pdf"],
    help="Upload your resume in PDF format for comprehensive analysis"
)

if uploaded_file is not None:
    st.success("✅ Resume uploaded successfully! Ready for analysis.")
    
    # Display file info
    file_details = {
        "Filename": uploaded_file.name,
        "File size": f"{uploaded_file.size / 1024:.2f} KB"
    }
    st.json(file_details)

# Enhanced button layout with categories
st.markdown("### 🔍 Choose Your Analysis")

# Create tabs for better organization
tab1, tab2, tab3 = st.tabs(["📊 **Resume Analysis**", "🎯 **Career Guidance**", "✍️ **Content Creation**"])

with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        submit1 = st.button("📋 Resume Overview", key="btn1")
        submit3 = st.button("📊 ATS Match Score", key="btn3")
        submit5 = st.button("🏆 Key Achievements", key="btn5")
    
    with col2:
        submit4 = st.button("🎯 Role Fit Analysis", key="btn4")
        submit8 = st.button("🔄 Transferable Skills", key="btn8")

with tab2:
    col3, col4 = st.columns(2)
    
    with col3:
        submit2 = st.button("📈 Skill Improvement", key="btn2")
        submit6 = st.button("🎓 Certification Suggestions", key="btn6")
    
    with col4:
        submit7 = st.button("👑 Leadership Assessment", key="btn7")

with tab3:
    col5, col6 = st.columns(2)
    
    with col5:
        submit9 = st.button("📝 Enhanced Resume", key="btn9")
    
    with col6:
        submit10 = st.button("💌 Cover Letter", key="btn10")

# Enhanced prompts with better formatting
input_prompts = {
    "resume_overview": """
    You are an experienced Technical Human Resource Manager. Your task is to review the provided resume against the job description. 
    Please provide a professional evaluation on whether the candidate's profile aligns with the role. 
    Highlight the strengths and weaknesses of the applicant in relation to the specified job requirements.
    Format your response with clear sections and bullet points for easy reading.
    """,
    
    "skill_improvement": """
    You are a highly experienced Career Coach with expertise in skill development and professional growth. 
    Your task is to analyze the candidate's resume in the context of the job description and provide actionable advice. 
    Suggest specific skills, certifications, or experiences the candidate should focus on to better align with the job requirements. 
    Highlight areas where the candidate excels and where there is room for improvement.
    Provide a prioritized action plan with timelines.
    """,
    
    "ats_match": """
    You are a skilled ATS (Applicant Tracking System) scanner with deep understanding of data science and ATS functionality. 
    Your task is to evaluate the resume against the provided job description. Give me the percentage of match if the resume matches the job description. 
    Format your response as:
    1. **MATCH PERCENTAGE**: X%
    2. **MISSING KEYWORDS**: List of important keywords not found
    3. **STRONG MATCHES**: Keywords that align well
    4. **RECOMMENDATIONS**: How to improve ATS score
    5. **FINAL THOUGHTS**: Overall assessment
    """,
    
    "role_fit": """
    You are a professional Career Advisor with expertise in evaluating candidate fit for specific roles. 
    Your task is to analyze the resume and job description to determine how well the candidate fits the role. 
    Provide a detailed breakdown of alignment across skills, experience, and other job requirements. 
    Conclude with a rating out of 10 that reflects the overall fit of the candidate for the role.
    Include specific examples from the resume to support your assessment.
    """,
    
    "achievements": """
    You are a seasoned Resume Analyst. Your task is to extract and highlight the candidate's most significant achievements 
    from their resume in the context of the job description. Focus on accomplishments that align strongly with the role 
    and showcase measurable impacts. Quantify achievements where possible and explain their relevance to the target position.
    """,
    
    "certifications": """
    You are a Career Development Expert specializing in certifications and training programs. Your task is to analyze the 
    resume and job description to recommend certifications that would enhance the candidate's qualifications for this role. 
    Focus on industry-recognized certifications that are most relevant to the position. Include estimated time to completion 
    and cost considerations where possible.
    """,
    
    "leadership": """
    You are an HR Manager with extensive experience in leadership assessment. Your task is to evaluate the resume to determine 
    the candidate's leadership potential based on their experiences, achievements, and skills. Provide a detailed assessment 
    and examples from the resume that demonstrate leadership qualities. Include recommendations for developing leadership skills further.
    """,
    
    "transferable_skills": """
    You are a Career Transition Specialist. Your task is to identify transferable skills from the candidate's resume that 
    can be applied effectively to the specified job role. Highlight skills that are versatile and demonstrate adaptability.
    Explain how these skills translate to the new role and provide examples of successful application.
    """,
    
    "enhanced_resume": """
    You are a Resume Writing Expert. Your task is to rewrite and enhance the resume to better highlight the candidate's 
    strengths and achievements in the context of the job description. Ensure the resume is ATS-friendly, well-formatted, 
    and compelling. Include action verbs, quantified achievements, and relevant keywords. Provide the enhanced resume in a 
    professional format.
    """,
    
    "cover_letter": """
    You are a Cover Letter Expert. Your task is to write a compelling, personalized cover letter for the candidate based on 
    their resume and the job description. The cover letter should highlight the most relevant experiences and achievements, 
    demonstrate enthusiasm for the role, and include a strong call-to-action. Format it professionally and ensure it 
    complements the resume effectively.
    """
}

# Function to handle responses with enhanced UI
def handle_response(button_pressed, prompt_key, title, icon):
    if button_pressed:
        if uploaded_file is not None:
            with st.spinner(f"🤖 Analyzing your resume... Please wait."):
                try:
                    pdf_content = input_pdf_setup(uploaded_file)
                    response = get_gemini_response(input_prompts[prompt_key], pdf_content, input_text)
                    with st.expander(f"{icon} {title}", expanded=True):
                        st.markdown(response)
                        
                        # Add download button for the response
                        st.download_button(
                            label="💾 Download Analysis",
                            data=response,
                            file_name=f"{title.lower().replace(' ', '_')}.txt",
                            mime="text/plain"
                        )
                except Exception as e:
                    st.error(f"❌ An error occurred: {str(e)}")
        else:
            st.warning("⚠️ Please upload your resume first to get personalized analysis!")

# Handle all button responses
handle_response(submit1, "resume_overview", "Resume Overview Analysis", "📋")
handle_response(submit2, "skill_improvement", "Skills Improvement Suggestions", "📈")
handle_response(submit3, "ats_match", "ATS Match Analysis", "📊")
handle_response(submit4, "role_fit", "Role Fit Assessment", "🎯")
handle_response(submit5, "achievements", "Key Achievements Highlight", "🏆")
handle_response(submit6, "certifications", "Certification Recommendations", "🎓")
handle_response(submit7, "leadership", "Leadership Potential Assessment", "👑")
handle_response(submit8, "transferable_skills", "Transferable Skills Analysis", "🔄")
handle_response(submit9, "enhanced_resume", "Enhanced Resume", "📝")
handle_response(submit10, "cover_letter", "Professional Cover Letter", "💌")

# Footer
st.markdown("""
    <div style="text-align: center; padding: 2rem; margin-top: 3rem;">
        <div style="background: rgba(255, 255, 255, 0.1); backdrop-filter: blur(10px); border-radius: 15px; padding: 1.5rem; border: 1px solid rgba(255, 255, 255, 0.2);">
            <p style="color: white; margin: 0; font-size: 0.9rem;">
                🚀 Made by Zia Khan Mohmand | Built for Career Success ✨
            </p>
        </div>
    </div>
""", unsafe_allow_html=True)