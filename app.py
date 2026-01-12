"""
Streamlit Web Interface for Long-Context NLP Classification System
Run with: streamlit run app.py
"""

import streamlit as st
import sys
import logging
from pathlib import Path
import json
import tempfile
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from utils.file_utils import read_text_file
from run_pipeline import PipelineRunner
from evaluation.validation import PipelineValidator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Character Backstory Validator",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS with 3D effects and novel-themed animations
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Crimson+Text:wght@400;600;700&family=Montserrat:wght@300;400;600;700&display=swap');
    
    /* Global Styles */
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        font-family: 'Montserrat', sans-serif;
    }
    
    /* Main Header with 3D Effect */
    .main-header {
        font-size: 3.5rem;
        font-weight: 700;
        background: linear-gradient(45deg, #ffd700, #ffed4e, #ffd700);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        margin: 2rem 0;
        font-family: 'Crimson Text', serif;
        text-shadow: 0 10px 30px rgba(255, 215, 0, 0.3);
        animation: floatHeader 3s ease-in-out infinite;
        transform-style: preserve-3d;
        perspective: 1000px;
    }
    
    @keyframes floatHeader {
        0%, 100% { transform: translateY(0px) rotateX(0deg); }
        50% { transform: translateY(-10px) rotateX(5deg); }
    }
    
    /* Sub-header with Book Animation */
    .sub-header {
        font-size: 1.3rem;
        color: #e0e0e0;
        text-align: center;
        margin-bottom: 3rem;
        font-weight: 300;
        letter-spacing: 1px;
        animation: fadeInUp 1s ease-out;
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* 3D Card Container */
    .card-3d {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 2rem;
        margin: 1.5rem 0;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
        transition: all 0.3s ease;
        transform-style: preserve-3d;
    }
    
    .card-3d:hover {
        transform: translateY(-5px) rotateX(2deg);
        box-shadow: 0 30px 80px rgba(0, 0, 0, 0.4);
        border-color: rgba(255, 215, 0, 0.3);
    }
    
    /* Book Opening Animation */
    .book-container {
        perspective: 1500px;
        margin: 2rem auto;
        text-align: center;
    }
    
    .book {
        width: 200px;
        height: 250px;
        position: relative;
        transform-style: preserve-3d;
        animation: bookFloat 4s ease-in-out infinite;
        margin: 0 auto;
    }
    
    @keyframes bookFloat {
        0%, 100% {
            transform: rotateY(0deg) translateY(0px);
        }
        50% {
            transform: rotateY(15deg) translateY(-15px);
        }
    }
    
    /* Success Box with 3D Effect */
    .success-box {
        background: linear-gradient(135deg, rgba(40, 167, 69, 0.2), rgba(40, 167, 69, 0.4));
        border-left: 6px solid #28a745;
        border-radius: 15px;
        padding: 2rem;
        margin: 2rem 0;
        backdrop-filter: blur(10px);
        box-shadow: 0 15px 35px rgba(40, 167, 69, 0.2);
        animation: slideInRight 0.5s ease-out, pulse 2s ease-in-out infinite;
        transform-style: preserve-3d;
    }
    
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(50px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes pulse {
        0%, 100% {
            box-shadow: 0 15px 35px rgba(40, 167, 69, 0.2);
        }
        50% {
            box-shadow: 0 20px 45px rgba(40, 167, 69, 0.4);
        }
    }
    
    .success-box h2 {
        color: #4ade80;
        font-size: 2rem;
        margin-bottom: 1rem;
        font-family: 'Crimson Text', serif;
        text-shadow: 0 2px 10px rgba(74, 222, 128, 0.3);
    }
    
    /* Error Box with 3D Effect */
    .error-box {
        background: linear-gradient(135deg, rgba(220, 53, 69, 0.2), rgba(220, 53, 69, 0.4));
        border-left: 6px solid #dc3545;
        border-radius: 15px;
        padding: 2rem;
        margin: 2rem 0;
        backdrop-filter: blur(10px);
        box-shadow: 0 15px 35px rgba(220, 53, 69, 0.2);
        animation: slideInLeft 0.5s ease-out, pulse 2s ease-in-out infinite;
    }
    
    @keyframes slideInLeft {
        from {
            opacity: 0;
            transform: translateX(-50px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    .error-box h2 {
        color: #f87171;
        font-size: 2rem;
        margin-bottom: 1rem;
        font-family: 'Crimson Text', serif;
        text-shadow: 0 2px 10px rgba(248, 113, 113, 0.3);
    }
    
    /* Warning Box */
    .warning-box {
        background: linear-gradient(135deg, rgba(255, 193, 7, 0.2), rgba(255, 193, 7, 0.4));
        border-left: 6px solid #ffc107;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1.5rem 0;
        backdrop-filter: blur(10px);
        box-shadow: 0 10px 25px rgba(255, 193, 7, 0.2);
    }
    
    /* Info Box */
    .info-box {
        background: linear-gradient(135deg, rgba(23, 162, 184, 0.2), rgba(23, 162, 184, 0.4));
        border-left: 6px solid #17a2b8;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1.5rem 0;
        backdrop-filter: blur(10px);
        box-shadow: 0 10px 25px rgba(23, 162, 184, 0.2);
    }
    
    /* Button Styles with 3D Effect */
    .stButton>button {
        background: linear-gradient(135deg, #ffd700, #ff9500);
        color: #1a1a2e;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 2rem;
        font-size: 1.1rem;
        font-weight: 600;
        box-shadow: 0 10px 25px rgba(255, 215, 0, 0.3);
        transition: all 0.3s ease;
        transform-style: preserve-3d;
        font-family: 'Montserrat', sans-serif;
    }
    
    .stButton>button:hover {
        background: linear-gradient(135deg, #ff9500, #ffd700);
        transform: translateY(-3px) scale(1.05);
        box-shadow: 0 15px 35px rgba(255, 215, 0, 0.5);
    }
    
    .stButton>button:active {
        transform: translateY(-1px) scale(1.02);
    }
    
    /* Metric Container with Glass Effect */
    .metric-container {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(255, 255, 255, 0.1);
        transition: all 0.3s ease;
        transform-style: preserve-3d;
    }
    
    .metric-container:hover {
        background: rgba(255, 255, 255, 0.12);
        transform: translateZ(10px);
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.3);
    }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(26, 26, 46, 0.95), rgba(15, 52, 96, 0.95));
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(255, 215, 0, 0.2);
    }
    
    [data-testid="stSidebar"] h2 {
        color: #ffd700;
        font-family: 'Crimson Text', serif;
    }
    
    /* Text Input Styling */
    .stTextInput>div>div>input,
    .stTextArea>div>div>textarea {
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 10px;
        color: #e0e0e0;
        padding: 0.75rem;
        transition: all 0.3s ease;
    }
    
    .stTextInput>div>div>input:focus,
    .stTextArea>div>div>textarea:focus {
        border-color: #ffd700;
        box-shadow: 0 0 20px rgba(255, 215, 0, 0.3);
        background: rgba(255, 255, 255, 0.12);
    }
    
    /* File Upload Styling */
    [data-testid="stFileUploader"] {
        background: rgba(255, 255, 255, 0.05);
        border: 2px dashed rgba(255, 215, 0, 0.3);
        border-radius: 15px;
        padding: 2rem;
        transition: all 0.3s ease;
    }
    
    [data-testid="stFileUploader"]:hover {
        border-color: rgba(255, 215, 0, 0.6);
        background: rgba(255, 255, 255, 0.08);
    }
    
    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        background: rgba(255, 255, 255, 0.05);
        border-radius: 15px;
        padding: 0.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 10px;
        color: #e0e0e0;
        font-weight: 600;
        padding: 0.75rem 1.5rem;
        transition: all 0.3s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(255, 215, 0, 0.2);
        color: #ffd700;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #ffd700, #ff9500);
        color: #1a1a2e;
    }
    
    /* Expander Styling */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.08);
        border-radius: 10px;
        color: #ffd700;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .streamlit-expanderHeader:hover {
        background: rgba(255, 215, 0, 0.2);
    }
    
    /* Progress Bar */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #ffd700, #ff9500);
    }
    
    /* Spinner Animation */
    .stSpinner > div {
        border-top-color: #ffd700 !important;
    }
    
    /* Scrollbar Styling */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #ffd700, #ff9500);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, #ff9500, #ffd700);
    }
    
    /* Page Divider */
    hr {
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent, #ffd700, transparent);
        margin: 2rem 0;
    }
    
    /* Loading Animation */
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* Fade In Animation */
    .fade-in {
        animation: fadeIn 1s ease-in;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    /* Title Glow Effect */
    .glow-text {
        text-shadow: 0 0 10px rgba(255, 215, 0, 0.5),
                     0 0 20px rgba(255, 215, 0, 0.3),
                     0 0 30px rgba(255, 215, 0, 0.2);
    }
    
    /* Novel Page Turn Effect */
    .page-turn {
        animation: pageTurn 0.6s ease-in-out;
    }
    
    @keyframes pageTurn {
        0% {
            transform: rotateY(0deg);
            opacity: 1;
        }
        50% {
            transform: rotateY(-90deg);
            opacity: 0.5;
        }
        100% {
            transform: rotateY(0deg);
            opacity: 1;
        }
    }
    
    /* Floating Particles Background */
    .particles {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        overflow: hidden;
        z-index: -1;
    }
    
    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'results' not in st.session_state:
    st.session_state.results = None
if 'processing' not in st.session_state:
    st.session_state.processing = False


def create_example_data():
    """Create example narrative and backstories."""
    narrative = """Sarah Martinez grew up in Portland, Oregon, where she spent her childhood 
exploring the forests and rivers of the Pacific Northwest. Her parents, both environmental 
scientists, instilled in her a deep love for nature and a curiosity about the world.

At age twelve, Sarah discovered her passion for renewable energy when she visited a wind 
farm on a school field trip. The sight of massive turbines harnessing the power of the wind 
left a lasting impression on her young mind.

Throughout high school, Sarah excelled in mathematics and physics. She spent countless hours 
in the library, reading about climate change and clean energy solutions. Her dedication paid 
off when she was accepted to MIT with a full scholarship.

At MIT, Sarah pursued a degree in Environmental Engineering. She joined a research lab focused 
on next-generation solar cells, working late nights to improve their efficiency. Her 
groundbreaking work on perovskite solar cells earned her recognition in the academic community.

After graduation, Sarah founded CleanTech Solutions, a startup developing affordable solar 
panels for residential use. She assembled a talented team of engineers and scientists who 
shared her vision of making clean energy accessible to everyone.

The company faced numerous challenges in its early years. Funding was scarce, and competing 
with established energy companies proved difficult. But Sarah's determination never wavered. 
She personally visited potential investors, presenting her vision with infectious enthusiasm.

Five years after its founding, CleanTech Solutions secured a major contract with a national 
retailer. The company's innovative solar panels were soon being installed on homes across the 
country, helping thousands of families reduce their carbon footprint and energy bills.

Today, Sarah continues to lead CleanTech Solutions as CEO. She speaks at conferences about 
the importance of clean energy and mentors young women interested in STEM careers. Her journey 
from a curious child in Portland to a leader in renewable energy inspires others to pursue 
their passions and make a difference in the world."""

    backstory_consistent = """Sarah was born and raised in Portland, Oregon. 
Her parents were environmental scientists who encouraged her interest in nature. 
She attended MIT on a full scholarship where she studied Environmental Engineering. 
She founded CleanTech Solutions after graduation to develop affordable solar panels. 
The company eventually secured a major contract with a national retailer."""

    backstory_inconsistent = """Sarah was born in Seattle, Washington to parents who were lawyers. 
She studied Business Administration at Stanford University. 
After graduating, she worked at a major oil company before starting her own tech consultancy. 
She has never been particularly interested in environmental issues."""

    return narrative, backstory_consistent, backstory_inconsistent


def process_classification(narrative_text, backstory_text, story_id):
    """Run the classification pipeline."""
    try:
        # Create temporary files with UTF-8 encoding
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f_narrative:
            f_narrative.write(narrative_text)
            narrative_path = f_narrative.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f_backstory:
            f_backstory.write(backstory_text)
            backstory_path = f_backstory.name
        
        # Run pipeline
        runner = PipelineRunner()
        results = runner.run(
            narrative_path=narrative_path,
            backstory_path=backstory_path,
            story_id=story_id
        )
        
        # Clean up temporary files
        Path(narrative_path).unlink()
        Path(backstory_path).unlink()
        
        return results
        
    except UnicodeDecodeError as e:
        logger.error(f"Encoding error: {str(e)}", exc_info=True)
        raise Exception(
            f"Encoding error reading file. The file may contain special characters. "
            f"Original error: {str(e)}. "
            f"Try saving your file as UTF-8 encoding, or the system will attempt to auto-detect the encoding."
        )
    except Exception as e:
        logger.error(f"Classification failed: {str(e)}", exc_info=True)
        raise


def display_results(results):
    """Display classification results with enhanced UI."""
    st.markdown('<hr>', unsafe_allow_html=True)
    st.markdown('<h2 style="color: #ffd700; font-family: Crimson Text, serif; text-align: center; margin: 2rem 0;">📊 Validation Results</h2>', unsafe_allow_html=True)
    
    # Main prediction
    prediction = results['prediction']
    confidence = results['confidence']
    
    if prediction == 1:
        st.markdown(f"""
<div class="success-box fade-in">
    <h2>✅ CONSISTENT BACKSTORY</h2>
    <div style="font-size: 1.2rem; color: #4ade80; margin: 1rem 0;">
        <strong>Confidence Score:</strong> <span style="font-size: 1.5rem; font-weight: 700;">{confidence*100:.1f}%</span>
    </div>
    <p style="color: #e0e0e0; font-size: 1.1rem; line-height: 1.8;">
        ✨ The proposed backstory demonstrates <strong>causal coherence</strong> with the character's narrative trajectory. 
        The historical experiences and formative events described can <strong>logically produce</strong> the observed 
        behavioral patterns, decision-making, and character development throughout the story.
    </p>
</div>
""", unsafe_allow_html=True)
    else:
        st.markdown(f"""
<div class="error-box fade-in">
    <h2>❌ INCONSISTENT BACKSTORY</h2>
    <div style="font-size: 1.2rem; color: #f87171; margin: 1rem 0;">
        <strong>Confidence Score:</strong> <span style="font-size: 1.5rem; font-weight: 700;">{confidence*100:.1f}%</span>
    </div>
    <p style="color: #e0e0e0; font-size: 1.1rem; line-height: 1.8;">
        ⚠️ The proposed backstory exhibits <strong>causal inconsistencies</strong> with the character's narrative arc. 
        The character's observed behaviors, motivations, and choices suggest that their future actions would 
        <strong>require a fundamentally different past</strong> than what has been proposed.
    </p>
</div>
""", unsafe_allow_html=True)
    
    # Metrics with 3D Cards
    st.markdown('<div class="card-3d">', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-container">
            <div style="font-size: 0.9rem; color: #999; margin-bottom: 0.5rem;">Prediction</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: {'#4ade80' if prediction == 1 else '#f87171'};">
                {"✓ Consistent" if prediction == 1 else "✗ Inconsistent"}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-container">
            <div style="font-size: 0.9rem; color: #999; margin-bottom: 0.5rem;">Confidence</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #ffd700;">
                {confidence*100:.1f}%
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-container">
            <div style="font-size: 0.9rem; color: #999; margin-bottom: 0.5rem;">Global Score</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #17a2b8;">
                {results['global_score']:.3f}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-container">
            <div style="font-size: 0.9rem; color: #999; margin-bottom: 0.5rem;">Total Claims</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #ff9500;">
                {results['num_claims']}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Detailed statistics
    st.markdown('<h3 style="color: #ffd700; font-family: Crimson Text, serif; margin: 2rem 0 1rem 0;">📈 Claim Analysis</h3>', unsafe_allow_html=True)
    
    result_obj = results['result']
    
    st.markdown('<div class="card-3d">', unsafe_allow_html=True)
    
    with col1:
        st.markdown(f"""
        <div class="metric-container">
            <div style="font-size: 0.9rem; color: #999; margin-bottom: 0.5rem;">✓ Supported Claims</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #4ade80;">
                {result_obj.supported_claims}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-container">
            <div style="font-size: 0.9rem; color: #999; margin-bottom: 0.5rem;">✗ Contradicted Claims</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #f87171;">
                {result_obj.contradicted_claims}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-container">
            <div style="font-size: 0.9rem; color: #999; margin-bottom: 0.5rem;">≈ Neutral Claims</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #ffc107;">
                {result_obj.neutral_claims}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Validation results
    if 'validation' in results:
        st.markdown('<h3 style="color: #ffd700; font-family: Crimson Text, serif; margin: 2rem 0 1rem 0;">✓ Quality Checks</h3>', unsafe_allow_html=True)
        
        validation = results['validation']
        
        st.markdown('<div class="card-3d">', unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"""
            <div class="metric-container">
                <div style="font-size: 0.9rem; color: #999; margin-bottom: 0.5rem;">Passed</div>
                <div style="font-size: 1.8rem; font-weight: 700; color: #4ade80;">
                    {validation['passed']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="metric-container">
                <div style="font-size: 0.9rem; color: #999; margin-bottom: 0.5rem;">Warnings</div>
                <div style="font-size: 1.8rem; font-weight: 700; color: #ffc107;">
                    {validation['warnings']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown(f"""
            <div class="metric-container">
                <div style="font-size: 0.9rem; color: #999; margin-bottom: 0.5rem;">Failed</div>
                <div style="font-size: 1.8rem; font-weight: 700; color: #f87171;">
                    {validation['failed']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Detailed validation results
        with st.expander("📋 View Detailed Validation Results"):
            for check in validation['results']:
                status = check['status']
                
                if status == 'pass':
                    st.markdown(f"✅ **{check['check']}**: {check['message']}")
                elif status == 'warning':
                    st.markdown(f"⚠️ **{check['check']}**: {check['message']}")
                else:
                    st.markdown(f"❌ **{check['check']}**: {check['message']}")
    
    # Decision explanation
    with st.expander("🧠 View Causal Decision Explanation"):
        from reasoning.global_consistency_classifier import explain_decision
        explanation = explain_decision(result_obj)
        st.markdown(f"""
        <div class="info-box">
            <pre style="color: #e0e0e0; white-space: pre-wrap; font-family: 'Courier New', monospace;">
{explanation}
            </pre>
        </div>
        """, unsafe_allow_html=True)
    
    # Raw results (JSON)
    with st.expander("🔧 View Raw Results (JSON)"):
        # Create serializable version
        display_results = {
            'story_id': results['story_id'],
            'prediction': results['prediction'],
            'confidence': results['confidence'],
            'global_score': results['global_score'],
            'num_claims': results['num_claims'],
            'num_chunks': results['num_chunks'],
            'statistics': {
                'supported_claims': result_obj.supported_claims,
                'contradicted_claims': result_obj.contradicted_claims,
                'neutral_claims': result_obj.neutral_claims,
                'constrained_claims': result_obj.constrained_claims
            }
        }
        
        if 'validation' in results:
            display_results['validation'] = results['validation']
        
        st.json(display_results)


def main():
    """Main Streamlit application."""
    
    # Header with 3D Animation
    st.markdown('''
        <div class="main-header glow-text">
            📚 Character Backstory Validator
        </div>
        <div class="sub-header">
            <strong>Causal Narrative Analysis</strong> • Verify whether a character's past can logically produce their future actions
        </div>
        <hr>
    ''', unsafe_allow_html=True)
    
    # Sidebar with enhanced styling
    st.sidebar.markdown('<h2 style="color: #ffd700; font-family: Crimson Text, serif;">⚙️ Configuration</h2>', unsafe_allow_html=True)
    
    # Input method selection
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📥 Input Method")
    input_method = st.sidebar.radio(
        "",
        ["Use Example Data", "Upload Files", "Paste Text"],
        label_visibility="collapsed"
    )
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🏷️ Story Identifier")
    story_id = st.sidebar.text_input(
        "",
        value=f"story_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        label_visibility="collapsed",
        help="Unique identifier for this analysis session"
    )
    
    # About section in sidebar
    st.sidebar.markdown("---")
    st.sidebar.markdown("### ℹ️ About")
    st.sidebar.markdown("""
    <div style='font-size: 0.85rem; line-height: 1.6; color: #ccc;'>
        <p>This system analyzes whether a character's proposed backstory can <strong>causally produce</strong> 
        their observed behaviors and story outcomes.</p>
        
        <p><strong>Key Features:</strong></p>
        <ul style='margin-left: 1rem;'>
            <li>🔍 Deep causal analysis</li>
            <li>📖 Full novel processing</li>
            <li>🎯 Evidence-based validation</li>
            <li>⚡ Real-time results</li>
        </ul>
        
        <p style='margin-top: 1rem;'><strong>How it works:</strong></p>
        <ol style='margin-left: 1rem;'>
            <li>Chunks narrative semantically</li>
            <li>Extracts backstory claims</li>
            <li>Maps claims to evidence</li>
            <li>Evaluates causal consistency</li>
        </ol>
    </div>
    """, unsafe_allow_html=True)
    
    # Stats in sidebar
    if st.session_state.results:
        st.sidebar.markdown("---")
        st.sidebar.markdown("### 📊 Session Stats")
        st.sidebar.metric("Last Analysis", story_id.split('_')[-2] if '_' in story_id else "N/A")
        st.sidebar.metric("Results Available", "Yes" if st.session_state.results else "No")
    
    # Main content area
    narrative_text = ""
    backstory_text = ""
    
    if input_method == "Use Example Data":
        st.markdown('''
        <div class="info-box fade-in">
            <strong>📝 Example Mode</strong><br>
            Using pre-loaded example data to demonstrate the causal validation system.
        </div>
        ''', unsafe_allow_html=True)
        
        example_type = st.radio(
            "Select Example Type",
            ["Consistent Backstory", "Inconsistent Backstory"],
            help="Choose to test with a causally consistent or inconsistent backstory"
        )
        
        narrative, backstory_consistent, backstory_inconsistent = create_example_data()
        narrative_text = narrative
        backstory_text = backstory_consistent if example_type == "Consistent Backstory" else backstory_inconsistent
        
        with st.expander("Preview Example Narrative"):
            st.text_area("Narrative", narrative_text, height=200, disabled=True)
        
        with st.expander("Preview Example Backstory"):
            st.text_area("Backstory", backstory_text, height=150, disabled=True)
    
    elif input_method == "Upload Files":
        st.markdown('''
        <div class="info-box fade-in">
            <strong>📤 File Upload Mode</strong><br>
            Upload your complete novel narrative and proposed character backstory as text files.
        </div>
        ''', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="card-3d">', unsafe_allow_html=True)
            st.markdown('<h4 style="color: #ffd700;">📖 Full Novel</h4>', unsafe_allow_html=True)
            narrative_file = st.file_uploader("Upload Narrative (.txt)", type=['txt'], key="narrative")
            if narrative_file:
                narrative_text = narrative_file.read().decode('utf-8')
                st.success(f"✓ Loaded: {len(narrative_text):,} characters")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="card-3d">', unsafe_allow_html=True)
            st.markdown('<h4 style="color: #ffd700;">🎭 Character Backstory</h4>', unsafe_allow_html=True)
            backstory_file = st.file_uploader("Upload Backstory (.txt)", type=['txt'], key="backstory")
            if backstory_file:
                backstory_text = backstory_file.read().decode('utf-8')
                st.success(f"✓ Loaded: {len(backstory_text):,} characters")
            st.markdown('</div>', unsafe_allow_html=True)
    
    else:  # Paste Text
        st.markdown('''
        <div class="info-box fade-in">
            <strong>✏️ Text Input Mode</strong><br>
            Paste your complete narrative and character backstory directly into the text areas below.
        </div>
        ''', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="card-3d">', unsafe_allow_html=True)
            narrative_text = st.text_area(
                "📖 Full Narrative",
                height=300,
                placeholder="Paste your complete novel or story here...",
                help="Paste the full narrative text of your novel"
            )
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="card-3d">', unsafe_allow_html=True)
            backstory_text = st.text_area(
                "🎭 Character Backstory",
                height=300,
                placeholder="Paste the character's backstory here...",
                help="Paste the proposed backstory you want to validate"
            )
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Run classification button with enhanced styling
    st.markdown('<hr>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        run_button = st.button(
            "🚀 Validate Backstory", 
            type="primary", 
            use_container_width=True,
            help="Analyze the causal consistency between backstory and narrative"
        )
    
    # Process classification
    if run_button:
        if not narrative_text or not backstory_text:
            st.markdown('''
            <div class="warning-box fade-in">
                <strong>⚠️ Missing Input</strong><br>
                Please provide both narrative and backstory text to proceed with validation.
            </div>
            ''', unsafe_allow_html=True)
        else:
            st.markdown('''
            <div class="info-box page-turn" style="text-align: center;">
                <h3 style="color: #17a2b8;">🔄 Analyzing Causal Consistency...</h3>
                <p>Processing your narrative and backstory. This may take 10-30 seconds.</p>
            </div>
            ''', unsafe_allow_html=True)
            
            with st.spinner(""):
                try:
                    # Run classification
                    results = process_classification(narrative_text, backstory_text, story_id)
                    st.session_state.results = results
                    
                    st.markdown('''
                    <div class="success-box fade-in" style="text-align: center;">
                        <h3>✅ Analysis Complete!</h3>
                        <p>Scroll down to view the detailed validation results.</p>
                    </div>
                    ''', unsafe_allow_html=True)
                    
                except Exception as e:
                    st.markdown(f'''
                    <div class="error-box fade-in">
                        <h3>❌ Processing Error</h3>
                        <p><strong>Error:</strong> {str(e)}</p>
                        <p>Please check your input and try again. If the error persists, verify your text encoding and formatting.</p>
                    </div>
                    ''', unsafe_allow_html=True)
                    logger.error(f"Classification error: {str(e)}", exc_info=True)
    
    # Display results if available
    if st.session_state.results:
        display_results(st.session_state.results)
    
    # Footer with enhanced styling
    st.markdown('<hr>', unsafe_allow_html=True)
    st.markdown("""
    <div style='text-align: center; padding: 2rem 0;'>
        <div style='font-size: 1.5rem; color: #ffd700; margin-bottom: 1rem;'>
            📚 Character Backstory Validator
        </div>
        <div style='color: #999; font-size: 0.9rem; line-height: 1.8;'>
            <p>Advanced Causal Narrative Analysis System</p>
            <p>Powered by Long-Context NLP • Built with Streamlit & Sentence Transformers</p>
            <p style='margin-top: 1rem;'>
                <a href='#' style='color: #ffd700; text-decoration: none; margin: 0 1rem;'>Documentation</a>
                <a href='#' style='color: #ffd700; text-decoration: none; margin: 0 1rem;'>GitHub</a>
                <a href='#' style='color: #ffd700; text-decoration: none; margin: 0 1rem;'>Support</a>
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
