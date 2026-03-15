"""
🛡️ AI Phishing Detection - User Interface (Ollama + Llama 3.2)
"""

import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="urllib3")
import urllib3
urllib3.disable_warnings(urllib3.exceptions.NotOpenSSLWarning)

import streamlit as st
import requests

st.set_page_config(
    page_title="🛡️ AI Phishing Detector",
    page_icon="🤖",
    layout="wide"
)

API_BASE = "http://127.0.0.1:8000"

st.markdown("""
<style>
    .metric-card { 
        padding: 1rem; 
        border-radius: 0.5rem; 
        border-left: 4px solid #4CAF50;
        background: #f9f9f9;
        margin: 0.5rem 0;
    }
    .reasoning-box {
        background: #1e1e1e;
        padding: 1rem;
        border-radius: 0.5rem;
        font-family: monospace;
    }
</style>
""", unsafe_allow_html=True)

def call_api(endpoint: str, data: dict):
    try:
        response = requests.post(f"{API_BASE}{endpoint}", json=data, timeout=60)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to API. Is the backend running?")
        return None
    except Exception as e:
        st.error(f"❌ API Error: {str(e)}")
        return None

def display_result(result: dict, title: str):
    st.subheader(f"📊 {title}")
    
    score = result.get('risk_score', 0)
    verdict = result.get('verdict', 'Unknown')
    
    if score >= 65:
        color = "red"
        emoji = "🔴"
    elif score >= 40:
        color = "orange" 
        emoji = "🟡"
    else:
        color = "green"
        emoji = "🟢"
    
    st.markdown(f"""
    <div class="metric-card" style="border-left-color: {color}">
        <h3>{emoji} Risk Score: <span style="color: {color}">{score}/100</span></h3>
        <p><strong>Verdict:</strong> {verdict}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Show AI Reasoning (NEW!)
    if 'reasoning' in result:
        st.markdown("### 🤖 AI Reasoning")
        st.info(result['reasoning'])
    
    # Show Detection Method
    if 'detection_method' in result:
        st.markdown(f"**Detection Method:** `{result['detection_method']}`")
    
    # Indicators
    indicators = result.get('indicators', [])
    if indicators:
        st.markdown("### 🔍 Detected Indicators")
        for ind in indicators:
            st.warning(f"• {ind}")
    
    # Technical Details
    with st.expander("🔧 Technical Details"):
        st.json(result.get('details', {}), expanded=False)

def main():
    st.title("🤖 AI Powered Phishing Detection System")
    st.markdown("*Powered by **Ollama + Llama 3.2** - Real LLM-based detection*")
    
    with st.sidebar:
        st.header("⚙️ Settings")
        st.info("Backend: `http://127.0.0.1:8000`")
        
        if st.button("🔄 Check API Status"):
            try:
                resp = requests.get(f"{API_BASE}/health", timeout=5)
                if resp.status_code == 200:
                    health = resp.json()
                    st.success("✅ API is healthy!")
                    st.info(f"🤖 AI Model: {health.get('ai_model', 'Unknown')}")
                    if health.get('ollama_available'):
                        st.success("✅ Ollama is connected!")
                    else:
                        st.warning("⚠️ Ollama not available (using fallback)")
                else:
                    st.error("❌ API returned error")
            except:
                st.error("❌ Cannot reach API")
        
        st.markdown("---")
        st.markdown("### 📚 How to Use")
        st.markdown("""
        1. **Email Tab**: Paste subject + body text
        2. **URL Tab**: Enter suspicious link
        3. **Combined**: Analyze full email with links
        4. Review AI reasoning and indicators
        """)
    
    tab1, tab2, tab3 = st.tabs(["📧 Email Analysis", "🔗 URL Analysis", "📦 Combined Analysis"])
    
    with tab1:
        st.header("Analyze Email Content")
        with st.form("email_form"):
            subject = st.text_input("Email Subject", placeholder="Example: Urgent: Verify Your Account")
            body = st.text_area("Email Body", height=200, placeholder="Paste the email content here...")
            submitted = st.form_submit_button("🔍 Analyze Email")
            
            if submitted and (subject or body):
                with st.spinner("🤖 Llama 3.2 is analyzing..."):
                    result = call_api("/analyze/email", {"subject": subject, "body": body})
                    if result:
                        display_result(result, "Email Analysis Result")
    
    with tab2:
        st.header("Analyze Suspicious URL")
        with st.form("url_form"):
            url = st.text_input("Enter URL", placeholder="https://suspicious-site.com/login")
            submitted = st.form_submit_button("🔍 Analyze URL")
            
            if submitted and url:
                with st.spinner("🔗 Checking URL..."):
                    result = call_api("/analyze/url", {"url": url})
                    if result:
                        display_result(result, "URL Analysis Result")
    
    with tab3:
        st.header("Full Email + URL Analysis")
        st.info("💡 Best for analyzing complete phishing emails with embedded links")
        
        with st.form("combined_form"):
            col1, col2 = st.columns(2)
            with col1:
                subject = st.text_input("Subject (optional)")
            with col2:
                urls_input = st.text_area("URLs (one per line, optional)")
            body = st.text_area("Email Body (optional)", height=150)
            
            submitted = st.form_submit_button("🔍 Full Analysis")
            
            if submitted:
                urls = [u.strip() for u in urls_input.split('\n') if u.strip()] if urls_input else []
                
                if not subject and not body and not urls:
                    st.warning("⚠️ Please enter at least subject, body, or URLs")
                else:
                    with st.spinner("🤖 Running comprehensive AI analysis..."):
                        payload = {"subject": subject or "", "body": body or "", "urls": urls}
                        result = call_api("/analyze/combined", payload)
                        if result:
                            display_result(result, "Combined Analysis Result")
    
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: gray; font-size: 0.9em;">
        🤖 AI Phishing Detector v2.0 | Powered by Ollama + Llama 3.2 | 
        <em>For educational purposes only.</em>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
