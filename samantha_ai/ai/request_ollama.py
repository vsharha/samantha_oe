import ollama

from samantha_ai.ai.client import parse_ai_response


def request_ollama(messages) -> dict:
    response = ollama.chat(
        messages=messages,
        model="mistral",
        stream=False,
        options={"temperature": 0.6, "top_p": 0.8},
    )

    return parse_ai_response(response['message']['content'])
