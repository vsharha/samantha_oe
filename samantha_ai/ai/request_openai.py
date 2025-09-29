from openai import OpenAI
import json

from samantha_ai.ai.request_cerebras import request_cerebras


def request_ai(system_prompt: str, user_text: str, temperature: float=0.6) -> dict:
    # print(system_prompt)
    # print(user_text)

    response_text: str = request_qwen(system_prompt, user_text, temperature)

    # response_text: str = request_cerebras(system_prompt, user_text, temperature)

    return response_text

def request_qwen(system_prompt: str, user_text: str, temperature: float=0.0) -> str:
    openai_api_key = "EMPTY"

    # openai_api_base = "http://localhost:8000/v1" # I'm running from my local machine with SSH tunneling
    openai_api_base = "http://eidf219-main.vms.os.eidf.epcc.ed.ac.uk:8000/v1" # I'm running from my team's VM

    client = OpenAI(
        api_key=openai_api_key,
        base_url=openai_api_base,
    )

    chat_response = client.chat.completions.create(
        model="Qwen/Qwen3-Coder-480B-A35B-Instruct-FP8",
        messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_text},
        ],
        max_tokens=32768,
        temperature=temperature,
        top_p=0.95,
        extra_body={
            "top_k": 20,
        },
    )
    return chat_response

def parse_ai_response(response_text: str) -> dict:
    response_text = response_text.strip()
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

    try:
        return json.loads(response_text)
    except json.decoder.JSONDecodeError as e:
        print(response_text)
        raise Exception(e)