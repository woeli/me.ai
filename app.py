import chatbot
import streamlit as st

st.set_page_config(
    page_title="Eliott Wolf | AI Assistant",
    page_icon="🤖",
    layout="centered",
)

# --- SIDEBAR ---
with st.sidebar:
    st.image("/Users/wolfeliott/Desktop/me.ia/photo.png", use_container_width=True)
    st.title("Eliott Wolf")
    st.caption("Data Science Consultant & GenAI Specialist")
    st.markdown("📍 Brussels, Belgium")
    st.markdown("✉️ eliott.wolf@sailpeak.com")
    st.markdown("📞 +32 484 49 09 60")
    st.markdown("[GitHub](https://github.com/woeli)")
    st.divider()

# --- HEADER ---
st.title("🤖 Chat with Eliott's AI Agent")
st.caption("Ask anything about Eliott's profile, skills, or experience.")

# --- INITIALIZE SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hi! I'm Eliott's AI agent. Ask me anything about his experience, skills, or background.",
        }
    ]

# Variable to capture button clicks
selected_prompt = None

# --- DISPLAY CHAT HISTORY ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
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
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Generate and render response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = chatbot.chat(prompt)
            except Exception as e:
                response = f"Sorry, something went wrong: {e}"
        st.markdown(response)

    # 3. Save assistant message & rerun to update UI state
    st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()