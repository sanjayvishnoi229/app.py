import streamlit as st
import tempfile
import os
import re
from langchain_community.document_loaders import PyPDFLoader

# --- UTILITY FUNCTIONS (Integrated from your helper files) ---
def clean_text(text):
    """Cleans extracted text by removing extra spaces and unwanted characters."""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def get_context_snippet(text, search_term, window=150):
    """Finds the search term and returns a character-based window of text."""
    idx = text.lower().find(search_term.lower())
    if idx == -1:
        return None
    
    start = max(0, idx - window)
    end = min(len(text), idx + len(search_term) + window)
    
    snippet = text[start:end]
    # Add ellipses if we are cutting off text
    prefix = "..." if start > 0 else ""
    suffix = "..." if end < len(text) else ""
    return f"{prefix}{snippet}{suffix}"

# --- STREAMLIT UI ---
st.set_page_config(page_title="DRDO SecurePDF Assistant", page_icon="🛡️", layout="wide")

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1a5f7a 0%, #2e8b57 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    [data-testid="stSidebar"] { background: #0d2b3e; }
    .summary-box {
        background: #f0f7f4;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #2e8b57;
        color: #1a1a1a;
        margin-bottom: 10px;
    }
    .highlight { background-color: #ffff00; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header"><h1>🛡️ DRDO SecurePDF Assistant</h1><p>Confidential Document Analysis | 100% Offline</p></div>', unsafe_allow_html=True)

# Session state initialization
if "pages" not in st.session_state:
    st.session_state.pages = []
if "file_name" not in st.session_state:
    st.session_state.file_name = ""

# Sidebar
with st.sidebar:
    st.header("📂 Document Upload")
    uploaded_file = st.file_uploader("Choose PDF File", type=["pdf"])
    
    if uploaded_file and st.button("🚀 Process Document", use_container_width=True):
        with st.spinner("Extracting & Cleaning Text..."):
            try:
                # Save to temp file
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    tmp.write(uploaded_file.getbuffer())
                    temp_path = tmp.name
                
                # Load and Clean
                loader = PyPDFLoader(temp_path)
                documents = loader.load()
                
                processed_pages = []
                for i, doc in enumerate(documents):
                    # APPLY YOUR CLEANING LOGIC HERE
                    cleaned = clean_text(doc.page_content)
                    processed_pages.append({"page": i+1, "text": cleaned})
                
                st.session_state.pages = processed_pages
                st.session_state.file_name = uploaded_file.name
                os.unlink(temp_path) # Clean up temp file
                st.success(f"✅ Loaded {len(processed_pages)} pages")
                
            except Exception as e:
                st.error(f"Error: {str(e)}")

# Main content
if st.session_state.pages:
    st.info(f"**Active File:** {st.session_state.file_name}")
    
    search_term = st.text_input("🔍 Search for keywords (e.g. 'Propulsion', 'Payload'):")
    
    if search_term:
        found_any = False
        for page in st.session_state.pages:
            if search_term.lower() in page["text"].lower():
                found_any = True
                st.write(f"### 📄 Page {page['page']}")
                
                snippet = get_context_snippet(page["text"], search_term)
                if snippet:
                    # Visual highlight
                    highlighted = re.sub(f"({re.escape(search_term)})", r'<span class="highlight">\1</span>', snippet, flags=re.IGNORECASE)
                    st.markdown(f'<div class="summary-box">{highlighted}</div>', unsafe_allow_html=True)
        
        if not found_any:
            st.warning("No matches found.")

    with st.expander("📖 Full Document Browser"):
        page_num = st.number_input("Go to Page", min_value=1, max_value=len(st.session_state.pages), step=1)
        st.text_area("Page Content", st.session_state.pages[page_num-1]["text"], height=400)
else:
    st.info("Please upload a PDF from the sidebar to begin analysis.")
