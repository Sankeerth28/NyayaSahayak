"""
Nyaya Sahayak - Streamlit Frontend
AI-powered Legal Assistant for Bharatiya Nyaya Sanhita (BNS) 2023
"""

import streamlit as st
import requests
import os
from dotenv import load_dotenv

load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Nyaya Sahayak - AI Legal Assistant",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Backend API URL
API_URL = os.getenv("API_URL", "http://localhost:10000")


# Custom CSS for compliance banner
st.markdown("""
<style>
    .compliance-banner {
        background-color: #d32f2f;
        color: white;
        padding: 1.2rem;
        border-radius: 8px;
        text-align: center;
        font-weight: bold;
        margin-bottom: 1.5rem;
        font-size: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .disclaimer-box {
        background-color: #fff3cd;
        border-left: 5px solid #ff9800;
        padding: 1.2rem;
        margin: 1.5rem 0;
        font-size: 0.95em;
        border-radius: 4px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        color: #333333;
    }
    .disclaimer-box strong {
        color: #222222;
    }
    .source-citation {
        background-color: #e3f2fd;
        border-left: 4px solid #1976d2;
        padding: 1rem;
        margin: 0.8rem 0;
        font-size: 0.9em;
        border-radius: 4px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        color: #1a237e;
    }
    .source-citation strong {
        color: #0d47a1;
        display: block;
        margin-bottom: 0.5rem;
        font-weight: 700;
    }
    .source-citation em {
        color: #1565c0;
        font-style: normal;
        font-weight: 600;
    }
    .chat-message {
        margin: 1rem 0;
        padding: 1rem;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)


# Compliance Banner (ALWAYS visible)
st.markdown("""
<div class="compliance-banner">
    ⚠️ AI-GENERATED ASSISTANCE - NOT LEGAL ADVICE - Consult a qualified lawyer for legal matters
</div>
""", unsafe_allow_html=True)


# Sidebar
with st.sidebar:
    col1, col2 = st.columns([1, 3])
    with col1:
        st.markdown("⚖️")
    with col2:
        st.markdown("### Nyaya Sahayak")
    
    st.markdown("*Bharatiya Nyaya Sanhita (BNS) 2023*")

    st.divider()
    st.markdown("### About")
    st.markdown("""
    Nyaya Sahayak is an AI-powered legal assistant
    designed to help you understand the Bharatiya
    Nyaya Sanhita, 2023.
    """)

    st.markdown("### Supported Languages")
    st.markdown("- 🇬🇧 English")
    st.markdown("- 🇮🇳 Hindi")

    st.divider()

    # Language selector
    language = st.selectbox(
        "Select Language / भाषा चुनें",
        options=["en", "hi"],
        format_func=lambda x: "English 🇬🇧" if x == "en" else "हिंदी 🇮🇳"
    )

    st.divider()

    # Sample queries
    st.markdown("### Sample Queries")
    if language == "hi":
        sample_queries = [
            "हत्या की सजा क्या है?",
            "चोरी और डकैती में अंतर",
            "आत्मरक्षा का अधिकार"
        ]
    else:
        sample_queries = [
            "What is the punishment for murder?",
            "Difference between theft and robbery",
            "Right to private defence"
        ]

    for query in sample_queries:
        if st.button(query, key=query[:20]):
            st.session_state["sample_query"] = query


# Main content area
st.title("⚖️ Nyaya Sahayak")
st.markdown("Your AI Legal Assistant for BNS 2023")

# Legal Disclaimer Box
st.markdown("""
<div class="disclaimer-box">
    <strong>⚖️ Legal Disclaimer:</strong> This AI-generated response is for informational purposes only
    and does not constitute legal advice. Always consult a qualified advocate for specific legal matters.
</div>
""", unsafe_allow_html=True)

# Chat interface
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        # Show sources if available
        if message.get("sources"):
            with st.expander("📚 View Cited Sections"):
                for source in message["sources"]:
                    st.markdown(f"""
                    <div class="source-citation">
                        <strong>{source.get('section', 'Unknown')}</strong><br>
                        Chapter: {source.get('chapter', 'N/A')}
                    </div>
                    """, unsafe_allow_html=True)

# Chat input
if prompt := st.chat_input("Ask about BNS 2023..."):
    # Add user message to chat
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Searching BNS 2023..."):
            try:
                # Call backend API
                response = requests.post(
                    f"{API_URL}/ask",
                    json={"query": prompt, "language": language},
                    timeout=30
                )

                if response.status_code == 200:
                    data = response.json()

                    # Handle SGI-wrapped response
                    if "data" in data:
                        # Response is wrapped in SGI format
                        answer_data = data.get("data", {})
                        if isinstance(answer_data, str):
                            import json
                            try:
                                answer_data = json.loads(answer_data)
                            except:
                                answer_data = {"answer": answer_data, "sources": []}

                        answer = answer_data.get("answer", "No response generated")
                        sources = answer_data.get("sources", [])
                    else:
                        # Direct response format
                        answer = data.get("answer", "No response generated")
                        sources = data.get("sources", [])

                    # Display answer
                    st.markdown(answer)

                    # Display sources
                    if sources:
                        st.markdown("### 📚 Cited BNS Sections:")
                        for source in sources:
                            section_num = source.get('section', 'Unknown')
                            chapter = source.get('chapter', 'N/A')
                            description = source.get('description', '')
                            st.markdown(f"""
                            <div class="source-citation">
                                <strong>Section {section_num}</strong><br>
                                <em>Chapter:</em> {chapter}
                                {f'<br><em>Details:</em> {description}' if description else ''}
                            </div>
                            """, unsafe_allow_html=True)

                    # Add to chat history
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                else:
                    error_msg = f"API Error: {response.status_code}"
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg,
                        "sources": []
                    })

            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot connect to backend API. Ensure the server is running.")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": "Cannot connect to backend API. Please try again later.",
                    "sources": []
                })
            except requests.exceptions.Timeout:
                st.error("❌ Request timed out. Please try again.")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": "Request timed out. Please try again.",
                    "sources": []
                })
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"An error occurred: {str(e)}",
                    "sources": []
                })

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; font-size: 0.8em;'>
        Nyaya Sahayak v1.0.0 | Powered by BNS 2023 | Built with FastAPI + Streamlit
    </div>
    """,
    unsafe_allow_html=True
)
