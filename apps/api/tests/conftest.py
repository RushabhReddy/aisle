import os

# Set before the app is imported, so tests never use real keys or send traces.
os.environ.update({
    "GROQ_API_KEY": "test",
    "GOOGLE_API_KEY": "test",
    "LANGSMITH_API_KEY": "test",
    "LANGSMITH_TRACING": "false"
})
