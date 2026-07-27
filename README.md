# me.ia

A Streamlit chatbot that answering questions from recruiters and visitors about my experience, skills, and background using Google's Gemini API.

## How it works

- [chatbot.py](chatbot.py) loads [me.md](me.md) (Eliott's profile) into a system prompt and starts a Gemini chat session (`gemini-3.1-flash-lite`) scoped to answering questions about that profile.
- [app.py](app.py) is the Streamlit UI: sidebar with contact info, a chat interface, and suggested starter prompts.

## Setup

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Create a `.env` file in the project root with your Gemini API key:

   ```
   GENAI_API_KEY=your_api_key_here
   ```

3. Run the app:

   ```bash
   streamlit run app.py
   ```

## Project structure

```
app.py                  # Streamlit UI
chatbot.py               # Gemini chat session + profile-grounded system prompt
me.md                     # Eliott's profile/background (used as chatbot context)
pictures/                 # Avatars and sidebar photo
.streamlit/config.toml    # Theme configuration
```

## Updating the profile

Edit [me.md](me.md) to change what the assistant knows about Eliott — it's injected directly into the system prompt on startup.

## Public Site Link
https://eliott-wolf.streamlit.app/
