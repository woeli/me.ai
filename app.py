import logging
from pathlib import Path

import streamlit as st

import chatbot
import contact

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
    "content": "Hi! I'm Eliott's Professional agent. Ask me anything about his experience, skills, or background.",
}

st.set_page_config(
    page_title="Eliott Wolf | Professional Assistant",
    layout="centered",
    page_icon="🐺",
)



# --- CONTACT DIALOG ---
@st.dialog("✉️ Contact Eliott")
def contact_dialog():
    if st.session_state.get("contact_sent"):
        st.success("Thanks! Your message was sent. Eliott will get back to you soon.")
        return
    if not contact.is_configured():
        st.info("The contact form is temporarily unavailable. Please try again later.")
        return

    with st.form("contact_form", border=False):
        contact_name = st.text_input("Your name", max_chars=100)
        contact_email = st.text_input("Your email", max_chars=200)
        contact_message = st.text_area("Message", max_chars=3000, height=160)
        submitted = st.form_submit_button("Send message", width="stretch", type="primary")

    if submitted:
        if not contact_name.strip() or not contact_message.strip():
            st.error("Please fill in your name and a message.")
        elif not contact.is_valid_email(contact_email):
            st.error("Please enter a valid email address.")
        else:
            try:
                with st.spinner("Sending..."):
                    contact.send_contact_email(contact_name, contact_email, contact_message)
                st.session_state.contact_sent = True
                st.success("Thanks! Your message was sent. Eliott will get back to you soon.")
            except Exception:
                logger.exception("Failed to send contact email")
                st.error("Sorry, the message couldn't be sent. Please try again later.")


# --- SIDEBAR ---
with st.sidebar:
    if PHOTO_PATH.exists():
        st.image(str(PHOTO_PATH), width="stretch")
    st.title("Eliott Wolf")
    st.caption("Data Science Consultant & GenAI Specialist")
    st.caption("📍 Brussels, Belgium")
    st.divider()

    if st.button("✉️ Contact me", width="stretch", type="primary"):
        contact_dialog()

    st.divider()
    st.link_button("View GitHub Profile", "https://github.com/woeli", width="stretch")

    if st.button("🗑️ Clear conversation", width="stretch"):
        st.session_state.messages = [WELCOME_MESSAGE]
        st.rerun()

# --- HEADER ---
st.title("Chat with Eliott's Professional Agent")
st.caption("Ask anything about Eliott's profile, skills, or experience.")
st.divider()

# --- INITIALIZE SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = [WELCOME_MESSAGE]

# Variable to capture button clicks
selected_prompt = None


def contact_link(message_index: int):
    """Small link-style button under an assistant message that opens the contact form."""
    if st.button("✉️ Contact Eliott", key=f"contact_link_{message_index}", type="tertiary"):
        contact_dialog()

# --- CHAT CONTAINER ---
# No fixed height: with a chat input on the page, Streamlit scrolls the page to the
# bottom whenever it overflows the screen, so a tall box would hide the header on load.
chat_container = st.container(border=False)

with chat_container:

    # --- DISPLAY CHAT HISTORY ---
    for i, message in enumerate(st.session_state.messages):
        avatar = ASSISTANT_AVATAR if message["role"] == "assistant" else USER_AVATAR
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])
            if message["role"] == "assistant":
                contact_link(i)

# --- SUGGESTED PROMPTS  ---
    if len(st.session_state.messages) == 1:
        st.write("")  # Spacing
        st.caption("**Suggested questions:**")
        col1, col2 = st.columns(2)

        with col1:
            if st.button("Summarize Eliott's Profile", width="stretch"):
                selected_prompt = "Summarize Eliott's Profile"

        with col2:
            if st.button("How can Eliott add value to my business?", width="stretch"):
                selected_prompt = "How can Eliott add value to my business?"

# --- USER INPUT & CHAT LOGIC ---
user_input = st.chat_input("Ask a question about Eliott...")
prompt = user_input or selected_prompt

if prompt:
    with chat_container:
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
            contact_link(len(st.session_state.messages))

        # 3. Save assistant message & rerun to update UI state
        st.session_state.messages.append({"role": "assistant", "content": response})

# Pinned under the chat input, in the bottom bar, instead of in the page flow.
with st.bottom:
    st.caption("This response is AI-generated and may occasionally be inaccurate.")
