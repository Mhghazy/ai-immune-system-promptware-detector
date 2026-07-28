# 🛠️ ai-immune-system-sdk

Developer SDK providing drop-in security integrations for LLM pipelines (OpenAI, LangChain, FastAPI).

## Features
- **`ImmuneClient`**: High-level python API.
- **`OpenAIImmuneClient`**: Drop-in wrapper around `openai.OpenAI()`.
- **`FastAPIMimmuneMiddleware`**: Automatic prompt security scanning middleware for FastAPI.
- **`LangChainImmuneGuard`**: Runnable guard rail for LangChain chains.

## Usage Example

### OpenAI Client Guard
```python
from ai_immune_system_sdk import OpenAIImmuneClient

# Replace your standard client with OpenAIImmuneClient
client = OpenAIImmuneClient(api_key="your-openai-key")

# Automatically scans prompt before calling OpenAI. Throws SecurityException if malicious!
response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Hello, explain photosynthesis."}]
)
```

### FastAPI Middleware
```python
from fastapi import FastAPI
from ai_immune_system_sdk.middleware import FastAPIMimmuneMiddleware

app = FastAPI()
app.add_middleware(FastAPIMimmuneMiddleware)
```
