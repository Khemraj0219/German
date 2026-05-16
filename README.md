# GermanMate AI Streamlit App

A simple German speaking companion app.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository.
2. Upload `app.py` and `requirements.txt`.
3. Go to Streamlit Community Cloud.
4. Click New app.
5. Select the repository and choose `app.py`.
6. Deploy.

## API options

- Free fallback works without API key.
- Groq needs a Groq API key.
- OpenRouter needs an OpenRouter API key.

For voice:
- Voice output uses your browser's built-in speech synthesis.
- Voice input helper uses browser speech recognition and works best in Chrome or Edge.
