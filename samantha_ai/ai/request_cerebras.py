from dotenv import load_dotenv
import os
from cerebras.cloud.sdk import Cerebras
load_dotenv()

def request_cerebras(system_prompt: str, user_text: str, temperature: float=0.0):
    client = Cerebras(
        api_key=os.environ.get("CEREBRAS_API_KEY")
    )

    response = client.chat.completions.create(
        messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_text},
        ],
        model='gpt-oss-120b',
        stream=False,
        max_completion_tokens=20000,
        temperature=temperature,
        top_p=0.8
    )

    return response.choices[0].message.content
