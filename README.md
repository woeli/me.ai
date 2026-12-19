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

   To enable the sidebar contact form, add SMTP credentials too (same keys in Streamlit Cloud → App settings → Secrets):

   ```
   SMTP_USER=you@example.com
   SMTP_PASSWORD=your_app_password   # Gmail/Workspace: create an App Password
   CONTACT_TO=you@example.com        # optional, defaults to SMTP_USER
   SMTP_HOST=smtp.gmail.com          # optional
   SMTP_PORT=465                     # optional, 587 for STARTTLS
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

### Weekly CV sync

[scripts/update_cv.py](scripts/update_cv.py) downloads the CV from a public Google Doc and writes it into `me.md` between `<!-- CV:START -->` and `<!-- CV:END -->` (the rest of the file is untouched). The [update-cv workflow](.github/workflows/update-cv.yml) runs it every Monday and commits the change, which redeploys the Streamlit app.

Setup: share the Google Doc as "Anyone with the link can view", then add a repository secret `CV_DOC_ID` containing the doc ID (the part between `/d/` and `/edit` in its URL). Run locally with `CV_DOC_ID=<id> python scripts/update_cv.py`.

## Ground-truth tests

[tests/ground_truth.json](tests/ground_truth.json) holds 10 reference questions with the facts each answer must contain (`must_include`: every group must match at least one of its alternatives) and must not contain (`must_not_include`). Matching ignores case and accents. Each question is sent to a fresh chat session, so the questions don't influence each other.

They run locally before every `git push` through the [pre-push hook](.githooks/pre-push), using the `GENAI_API_KEY` from `.env`; a failing test cancels the push. Enable the hook once per clone:

```bash
pip install -r requirements-dev.txt
git config core.hooksPath .githooks
```

Run the tests by hand with `python -m pytest tests -v`, or skip them for one push with `git push --no-verify`.

When the CV legitimately changes (new job, new certification…), update the matching case in `ground_truth.json`.

## Public Site Link
https://eliott-wolf.streamlit.app/
