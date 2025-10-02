"""Qwen API client"""
from openai import OpenAI
import json

TEMPERATURE = 0.6
MAX_TOKENS = 32768


def request_ai(messages) -> dict:
    """Request response from Qwen model"""
    client = OpenAI(
        api_key="EMPTY",
        # base_url="http://eidf219-network-machine.vms.os.eidf.epcc.ed.ac.uk:8000/v1"
        base_url="http://host.docker.internal:8000/v1"
    )

    response = client.chat.completions.create(
        model="Qwen/Qwen3-Coder-480B-A35B-Instruct-FP8",
        messages=messages,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
        top_p=0.8,
        extra_body={"top_k": 20}
    )

    return parse_ai_response(response.choices[0].message.content)

def parse_ai_response(response_text: str) -> dict:
    response_text = response_text.strip()

    # Handle double curly braces (Gemini sometimes returns {{ instead of {)
    response_text = response_text.replace("{{", "{").replace("}}", "}")

    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        start: int = 0
        if "```json" in response_text:
            start = response_text.find("```json") + 7
        elif "```" in response_text:
            start = response_text.find("```") + 3

        if start != 0:
            end: int = response_text.find("```", start)
            if end != -1:
                response_text = response_text[start:end]

        return json.loads(response_text)