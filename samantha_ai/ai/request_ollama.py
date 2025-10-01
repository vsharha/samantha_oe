import ollama

def request_ollama(messages) -> str:
    response = ollama.chat(
        messages=messages,
        model="mistral",
        stream=False,
        max_completion_tokens=20000,
        temperature=0.6,
        top_p=0.8
    )

    return parse_ai_response(response['message']['content'])
