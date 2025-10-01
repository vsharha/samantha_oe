import google.generativeai as genai
import os
from dotenv import load_dotenv

from samantha_ai.ai.client import parse_ai_response

# Suppress gRPC warnings
os.environ['GRPC_VERBOSITY'] = 'ERROR'
os.environ['GLOG_minloglevel'] = '2'

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

def request_gemini(messages: list[dict], model: str = "gemini-2.5-flash", temperature: float=0.6) -> dict:
    genai.configure(api_key=GEMINI_API_KEY)

    # Extract system prompt if first message is system message
    system_prompt = None
    conversation_messages = messages

    if messages and messages[0].get("role") == "system":
        system_prompt = messages[0].get("content")
        conversation_messages = messages[1:]

    generative_model = genai.GenerativeModel(model, system_instruction=system_prompt)

    # Convert messages to Gemini format
    gemini_messages = []
    for msg in conversation_messages:
        role = msg.get("role")
        # Gemini uses "model" instead of "assistant"
        if role == "assistant":
            role = "model"
        gemini_messages.append({
            "role": role,
            "parts": [msg.get("content")]
        })

    response = generative_model.generate_content(
        contents=gemini_messages,
        generation_config=genai.GenerationConfig(
            temperature=temperature,
            response_mime_type="application/json",
        ),
    )

    try:
        return parse_ai_response(response.text)
    except Exception as e:
        # Debug: print what Gemini actually returned
        print(f"\n[DEBUG] Gemini response that failed to parse:")
        print("=" * 60)
        print(response.text)
        print("=" * 60)
        raise
