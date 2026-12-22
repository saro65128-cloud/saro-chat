# Saro Chatbot

A beginner-friendly chatbot built with Python, Streamlit, and the Groq Python SDK.
It keeps conversation history for the current browser session, sends that context
with each request, and lets you clear the conversation or change the model.

## What you need

- Python 3.10 or later
- A Groq API key
- Visual Studio Code (optional)

## Get a Groq API key

1. Sign in or create an account at [Groq Console](https://console.groq.com/).
2. Open [API Keys](https://console.groq.com/keys) and create a key.
3. Copy it once and keep it private. Do not paste it into source code, chat, or a
   public repository.

## Install and configure

Open this project folder in VS Code, then open **Terminal → New Terminal**.
Run these commands from the folder containing `app.py`:

```powershell
# Optional: create an isolated environment if this project does not have one yet
python -m venv .venv

# Activate it in PowerShell
.\.venv\Scripts\Activate.ps1

# Install the project dependencies
pip install -r requirements.txt

# Create your local environment file from the example
Copy-Item .env.example .env
```

Open `.env` and replace the example value with your key:

```dotenv
GROQ_API_KEY=your_actual_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

`.env` is ignored by Git. Keep the key private and never commit that file. The
model setting is optional; it must be a model ID available to your Groq account.
You can also change the model ID in the app's sidebar.

If PowerShell prevents environment activation, either allow scripts for your
current terminal as appropriate for your machine or run the commands directly
through `.venv\Scripts\python.exe` and `.venv\Scripts\streamlit.exe`.

## Run the chatbot

In the VS Code terminal, from the project folder:

```powershell
streamlit run app.py
```

Streamlit opens the app in your browser. Type a message or choose a suggested
prompt. Use **Previous** and **Next** in the sidebar to browse conversation turns.
Use **Clear chat** to remove the conversation and start again.

## Project files

- `app.py` — Streamlit interface, session-based conversation history, and Groq
  API integration.
- `.env.example` — safe template for local environment variables.
- `.env` — your local API key; create this from `.env.example` and do not commit.
- `.gitignore` — excludes `.env` and the virtual environment.
- `requirements.txt` — Python package dependencies.
- `README.md` — setup and run instructions.

The app uses a 30-second API timeout, handles invalid keys, rate limits,
connection failures, and other Groq API errors with user-friendly messages.
