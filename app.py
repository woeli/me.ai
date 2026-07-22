import logging
from pathlib import Path

import streamlit as st

import chatbot

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

APP_DIR = Path(__file__).parent
PICTURES_DIR = APP_DIR / "pictures"
PHOTO_PATH = PICTURES_DIR / "photo.png"
USER_AVATAR_PATH = PICTURES_DIR / "user.png"
ASSISTANT_AVATAR_PATH = PICTURES_DIR / "chatbot-logo.png"

USER_AVATAR = str(USER_AVATAR_PATH) if USER_AVATAR_PATH.exists() else None
ASSISTANT_AVATAR = str(ASSISTANT_AVATAR_PATH) if ASSISTANT_AVATAR_PATH.exists() else "🤖"


WELCOME_MESSAGE = {
    "role": "assistant",
    "content": "Hi! I'm Eliott's AI agent. Ask me anything about his experience, skills, or background.",
}

st.set_page_config(
    page_title="Eliott Wolf | AI Assistant",
    page_icon="🤖",
    layout="centered",
)

# --- STYLING ---
st.markdown("""
   <style>
        /* Hide Default Streamlit Menu & Footer */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        /* Sidebar Button Full Width */
        [data-testid="stSidebar"] .stButton button,
        [data-testid="stSidebar"] a[data-testid="stBaseLinkButton-secondary"] {
            width: 100%;
        }

        /* USER CHAT MESSAGE BOX */
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
            background-color: #1E293B !important; /* Elegant slate blue fill */
            border: 1px solid #334155 !important;  /* Subtle border */
            border-radius: 12px !important;
            padding: 12px 16px !important;
        }

        /* ASSISTANT CHAT MESSAGE BOX */
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
            background-color: #0F172A !important; /* Slightly darker slate fill */
            border: 1px solid #1E293B !important;
            border-radius: 12px !important;
            padding: 12px 16px !important;
        }

        /* ENSURE SHARP CONTRAST FOR ALL CHAT TEXT */
        [data-testid="stChatMessage"] p {
            color: #F8FAFC !important;
            font-size: 0.95rem;
            line-height: 1.5;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- SIDEBAR ---
with st.sidebar:
    if PHOTO_PATH.exists():
        st.image(str(PHOTO_PATH), use_container_width=True)
    st.title("Eliott Wolf")
    st.caption("Data Science Consultant & GenAI Specialist")
    st.divider()

    st.markdown("**📍 Location**")
    st.markdown("Brussels, Belgium")
    st.markdown("**✉️ Email**")
    st.markdown("[eliott.wolf@sailpeak.com](mailto:eliott.wolf@sailpeak.com)")
    st.markdown("**📞 Phone**")
    st.markdown("+32 484 49 09 60")

    st.divider()
    st.link_button("View GitHub Profile", "https://github.com/woeli", use_container_width=True)

    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = [WELCOME_MESSAGE]
        st.rerun()

# --- HEADER ---
st.title("Chat with Eliott's AI Agent")
st.caption("Ask anything about Eliott's profile, skills, or experience.")
st.divider()

# --- INITIALIZE SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = [WELCOME_MESSAGE]

# Variable to capture button clicks
selected_prompt = None

# --- DISPLAY CHAT HISTORY ---
for message in st.session_state.messages:
    avatar = ASSISTANT_AVATAR if message["role"] == "assistant" else USER_AVATAR
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# --- SUGGESTED PROMPTS (Placed right below the welcome message) ---
if len(st.session_state.messages) == 1:
    st.write("")  # Spacing
    st.caption("**Suggested questions:**")
    col1, col2 = st.columns(2)

    with col1:
        if st.button("Summarize Eliott's Profile", use_container_width=True):
            selected_prompt = "Summarize Eliott's Profile"

    with col2:
        if st.button("How can Eliott add value to my business?", use_container_width=True):
            selected_prompt = "How can Eliott add value to my business?"

# --- USER INPUT & CHAT LOGIC ---
user_input = st.chat_input("Ask a question about Eliott...")
prompt = user_input or selected_prompt

if prompt:
    # 1. Append & render user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar=USER_AVATAR):
        st.markdown(prompt)

    # 2. Generate and render response
    with st.chat_message("assistant", avatar=ASSISTANT_AVATAR):
        with st.spinner("Thinking..."):
            try:
                response = chatbot.chat(prompt)
            except Exception:
                logger.exception("Chatbot failed to generate a response")
                response = (
                    "Sorry, I'm having trouble responding right now. "
                    "Please try again in a moment, or reach out to Eliott directly."
                )
        st.markdown(response)

    # 3. Save assistant message & rerun to update UI state
    st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()

st.caption("This assistant is AI-generated and may occasionally be inaccurate.")
